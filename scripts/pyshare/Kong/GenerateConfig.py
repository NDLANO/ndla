import os
import uuid
from typing import cast

import requests
from argparse import Namespace, ArgumentParser
from .Plugins import PluginManager
from .Consumers import Consumers
from .Services import ServiceManager
from ..command import Command
import ruamel.yaml as yaml
from .. import ndla_settings as settings
from ..ndla_utils import error_message, info_message, milestone_message
from ..gateway.model.api_gateway_config_models import (
    kong_config_from_config_file,
    KongConfig,
)


class GenerateConfig(Command):
    def __init__(self, args: Namespace):
        super().__init__(args)
        self.env: str = self.args.env
        self.data: KongConfig = kong_config_from_config_file()
        self.update_uuids: bool = (
            self.args.update_uuids if hasattr(self.args, "update_uuids") else False
        )
        self.uuids: dict[str, str] = self.get_uuids()

    def read_uuids(self) -> dict[str, str] | None:
        prints_dir = self.get_path()
        file_path = os.path.join(prints_dir, "uuids.yml")
        try:
            with open(file_path, "r") as file:
                data = yaml.safe_load(file)
            return cast(dict[str, str], data)
        except Exception as e:
            print(f"Failed to read uuids file: {e}")
            return None

    def create_uuid_service_dict(
        self, existing_uuids: dict[str, str] | None
    ) -> dict[str, str]:
        uuid_services = self.args.update_uuid_for_service
        fallback_uuids: dict[str, str] = {}
        service_uuids = existing_uuids if existing_uuids is not None else fallback_uuids
        for routes, types in self.data.routes.items():
            if uuid_services is None or routes in uuid_services:
                service_uuids[f"{routes}_secured"] = str(uuid.uuid4())
                service_uuids[f"{routes}_open"] = str(uuid.uuid4())
        return service_uuids

    def save_uuid_file(self, uuids: dict[str, str]) -> None:
        prints_dir = self.get_path()
        file_path = os.path.join(prints_dir, "uuids.yml")
        try:
            with open(file_path, "w") as file:
                yaml.dump(uuids, file)
        except Exception as e:
            print(f"Failed to save uuids file: {e}")

    def get_uuids(self) -> dict[str, str]:
        read_uuids = self.read_uuids()
        if (
            read_uuids
            and not self.update_uuids
            and self.args.update_uuid_for_service is None
        ):
            return read_uuids

        uuids = self.create_uuid_service_dict(read_uuids)
        self.save_uuid_file(uuids)
        return uuids

    def get_path(self) -> str:
        if self.env == "local":
            prints_dir = os.path.join(
                settings.ndla_deploy_path, "scripts", "pyshare", "Kong", "locals"
            )
        else:
            prints_dir = os.path.join(
                settings.terraform_kubernetes_dir, self.env, "kubernetes", "Kong"
            )
        os.makedirs(prints_dir, exist_ok=True)
        return prints_dir

    def create_config(self) -> None:
        consumers = Consumers(self.env, self.data)
        services = ServiceManager(self.env, self.uuids, self.data)
        plugins = PluginManager(self.env, self.uuids, self.data)

        self.generate_globals_file()

        configs = {
            "consumers": consumers.generate_consumers(),
            "services": services.generate_services(),
            "plugins": plugins.generate_plugins(),
        }

        prints_dir = self.get_path()

        for config_name, config_data in configs.items():
            self.print_to_file(prints_dir, config_name, config_data)
        if self.env == "local":
            self.combine_and_print_configs(prints_dir, configs)
            if self.args.auto_apply_local:
                local_api_gateway = self._get_local_api_gateway()
                self._upload_config(local_api_gateway, settings.kong_local_config_file)

    def generate_globals_file(self) -> None:
        yaml_content = """_format_version: "1.1" """
        prints_dir = self.get_path()
        global_file_path = os.path.join(prints_dir, "globals.yml")
        with open(global_file_path, "w") as file:
            file.write(yaml_content)

    def combine_and_print_configs(
        self, prints_dir: str, configs: dict[str, str]
    ) -> None:
        globals_file_path = os.path.join(prints_dir, "globals.yml")
        try:
            with open(globals_file_path, "r") as file:
                globals_content = file.read()
            configs["globals"] = globals_content
        except FileNotFoundError:
            print(f"Warning: 'globals.yml' not found in {prints_dir}. Skipping.")

        order = ["globals", "consumers", "plugins", "services"]

        combined_config = ""
        for key in order:
            if key in configs:
                combined_config += f"{configs[key]}\n"

        with open(settings.kong_local_config_file, "w") as file:
            file.write(combined_config)

    def print_to_file(
        self, prints_dir: str, config_name: str, config_data: str
    ) -> None:
        file_path = os.path.join(prints_dir, f"{config_name}.yml")
        with open(file_path, "w") as file:
            file.write(config_data)

    def start(self) -> None:
        if self.args.apply_local:
            if self.args.env != "local":
                error_message("Cannot apply local config to non-local environment")
                return
            info_message("Applying local config to Kong")
            local_api_gateway = self._get_local_api_gateway()
            self._upload_config(local_api_gateway, settings.kong_local_config_file)
            milestone_message("Local config applied to Kong")
            return
        info_message(f"Generating Kong config for {self.env}")
        self.create_config()
        milestone_message(f"Kong config generated for {self.env}")

    def _upload_config(self, url: str, file_path: str) -> None:
        try:
            with open(file_path, "r") as file:
                files = {"config": file}
                response = requests.post(url, files=files)
                if response.status_code == 200 or response.status_code == 201:
                    info_message("Config uploaded successfully!")
                else:
                    error_message(
                        f"Failed to upload config. Status code: {response.status_code}"
                    )
                    info_message(f"Response: {response.text}")
        except IOError as e:
            print("Error:", e)

    def _get_local_api_gateway(self) -> str:
        return (
            f"http://localhost:{self.args.override_local_port}/config"
            if self.args.override_local_port
            else "http://localhost:8001/config"
        )

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument(
            "env", help="Specify the environment to generate config for"
        )
        parser.add_argument(
            "--update-uuids", action="store_true", help="Update the uuids file"
        )
        parser.add_argument(
            "--update-uuid-for-service",
            nargs="*",
            help="Update the uuids file for x services",
        )
        parser.add_argument(
            "--apply-local", action="store_true", help="Only apply local config to Kong"
        )
        parser.add_argument(
            "--auto-apply-local",
            action="store_true",
            help="Apply local config to Kong after generating",
        )
        parser.add_argument(
            "--override-local-port",
            type=int,
            help="Override the local port for Kong (default:8001)",
        )

    @staticmethod
    def help() -> str:
        return "Generate configuration files for specified environments"
