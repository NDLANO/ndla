from typing import cast, Any

import tabulate
from termcolor import colored
from argparse import Namespace, ArgumentParser

from ..command import Command
from ..componentinfo import ComponentInfo
from ..deploy import deploy, get_values, get_timeout
from ..helm import Helm
from ..ndla_utils import milestone_message, info_message, confirm


class MigrateDeployments(Command):
    @staticmethod
    def help() -> str:
        return "Migrate deployed versions from one environment to another."

    def __init__(self, args: Namespace):
        super().__init__(args)

        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment

    def generate_version_table(
        self,
        from_deployments: dict[str, dict[Any, Any]],
        to_deployments: dict[str, dict[Any, Any]],
    ) -> str:
        unavailable = {
            k: v for k, v in to_deployments.items() if k not in from_deployments
        }
        headers = [
            colored(x, attrs=["bold"])
            for x in ["Component", "Existing Version", "", "New Version"]
        ]
        rows = []

        for name, deployment in from_deployments.items():
            existing_chart = (
                to_deployments.get(name, {}).get("chart", "n/a").split("-")[-1]
            )
            existing_version = to_deployments.get(name, {}).get("app_version")

            if not existing_version:
                existing_version_display = colored(
                    "MISSING (There might be a reason for this)", "yellow"
                )
            else:
                existing_version_display = colored(
                    existing_version + " ({})".format(existing_chart), attrs=["dark"]
                )

            new_version = deployment.get("app_version", "n/a")
            new_chart = deployment.get("chart", "").split("-")[-1]

            if new_version == existing_version and new_chart == existing_chart:
                new_version_display = "ALREADY DEPLOYED (Skipping deployment)"
            else:
                new_version_display = new_version + " ({})".format(new_chart)

            row = [name, existing_version_display, "->", new_version_display]
            if new_version == existing_version and new_chart == existing_chart:
                row = [colored(x, "green") for x in row]

            rows.append(row)

        for name, deployment in unavailable.items():
            row = [
                name,
                deployment.get("app_version", "n/a"),
                "->",
                "MISSING (Skipping deployment)",
            ]
            rows.append([colored(item, "red") for item in row])

        tabs = tabulate.tabulate(rows, headers, tablefmt="plain")
        return tabs

    def start(self) -> None:
        components_to_migrate = self.args.component

        if not self.from_env or self.from_env == "latest":
            all_from_deployments = cast(
                dict[str, dict[str, str]], Helm(self.to_env).get_all_latest()
            )
            from_deployments = {
                name: chart
                for name, chart in all_from_deployments.items()
                if name in components_to_migrate
            }
        else:
            all_from_deployments = {
                "-".join(chart["chart"].split("-")[:-1]): chart
                for chart in Helm(self.from_env).list()
            }
            from_deployments = {
                name: chart
                for name, chart in all_from_deployments.items()
                if name in components_to_migrate
            }

        all_to_deployments = {
            "-".join(chart["chart"].split("-")[:-1]): chart
            for chart in Helm(self.to_env).list()
        }

        to_deployments = {
            name: chart
            for name, chart in all_to_deployments.items()
            if name in components_to_migrate
        }

        info_message(f"Deploying the following versions to {self.to_env}", bold=True)
        tabs = self.generate_version_table(from_deployments, to_deployments)
        print("\n" + tabs + "\n")

        if (
            confirm("Are you sure you would like to continue?", default=False)
            or self.args.yes
        ):
            milestone_message(f"Deploying the following versions to {self.to_env}...")

            for name, component in from_deployments.items():
                new_version = component["app_version"]
                info = ComponentInfo(self.to_env, name, new_version)
                old_version = to_deployments.get(name, {}).get("app_version")
                if old_version == new_version:
                    msg = f"Skipping deploy of {info} since {info} is already deployed in '{self.to_env}' environment"
                    milestone_message(msg)
                    continue

                extra_env_values = get_values(self.args.extra_env)
                migration_values = (
                    {"disableLivenessProbe": "true"} if self.args.migration else {}
                )
                timeout = get_timeout(self.args.timeout, self.args.migration)

                deploy(
                    info,
                    timeout=timeout,
                    values={**extra_env_values, **migration_values},
                )

                if self.args.migration:
                    deploy(info, timeout=timeout, values=extra_env_values)

            milestone_message("Deployments finished!")

        return

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.description = MigrateDeployments.help()
        parser.add_argument(
            "from_environment",
            nargs="?",
            help="Environment to get versions of components to deploy. Skip this or use 'latest' to deploy latest version to to_environment.",
        )
        parser.add_argument(
            "to_environment", help="Environment to deploy components in."
        )

        parser.add_argument(
            "-c",
            "--component",
            help="Name of component to migrate database for. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "-m",
            "--missing",
            action="store_true",
            help="Dont skip deployments that are missing in the receiving environment.",
        )
        parser.add_argument(
            "--yes",
            "-y",
            action="store_true",
            help="Skip interactive checks to make sure you know what you are doing.",
        )

        parser.add_argument(
            "--timeout",
            "-t",
            help="Timeout before rollback if atomic upgrade not finished, defaults to: 5m0s",
        )
        parser.add_argument(
            "--extra-env",
            "-e",
            help="Extra environment variable to add to deployment",
            action="append",
        )
        parser.add_argument(
            "--migration",
            "-l",
            help="Pass migration environment variable to chart, this will disable liveness health checks and allow deployment to take a long time.",
            action="store_true",
        )
