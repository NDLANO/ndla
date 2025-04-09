import abc
import json
from argparse import Namespace, ArgumentParser
from pprint import pprint
from typing import Any

from ..command import Command
from ..kubectl import ConfigMaps
from ..ndla_boto3 import AWSClient
from ..ndla_utils import info_message, warning_message, milestone_message, error_message
from ..ApiClients.ApiClientBase import InternApiClientBase


def get_extension(fn: str) -> str | None:
    splitted = fn.split(".")
    if len(splitted) < 2:
        return None
    return splitted[-1]


class MigrateContentBase(Command):
    dump_cli: InternApiClientBase
    upload_cli: InternApiClientBase
    ids_in_file = None

    def __init__(
        self,
        args: Namespace,
        s3_bucket_name: str | None = None,
        local_s3: str | None = None,
    ):
        super().__init__(args)
        self.from_env: str = self.args.from_environment
        self.to_env: str = self.args.to_environment
        if s3_bucket_name and local_s3:
            self.to_s3 = (
                ConfigMaps(self.to_env).get_common_key(s3_bucket_name) or local_s3
            )
            self.from_s3 = (
                ConfigMaps(self.from_env).get_common_key(s3_bucket_name) or local_s3
            )

    def should_include_id(self, dump: dict[Any, Any]) -> bool:
        dump_id = dump["id"]
        should_include = True

        id_above_lower_limit = (not self.args.from_id) or (
            self.args.from_id and dump_id >= self.args.from_id
        )
        id_below_upper_limit = (not self.args.to_id) or (
            self.args.to_id and dump_id <= self.args.to_id
        )
        id_in_file = (not self.ids_in_file) or (dump_id in self.ids_in_file)

        should_include &= id_above_lower_limit
        should_include &= id_below_upper_limit
        should_include &= id_in_file

        return should_include

    @abc.abstractmethod
    def import_single_dump(
        self,
        api_cli: InternApiClientBase,
        dump: dict[Any, Any],
        from_aws_credentials: dict[str, str],
        to_aws_credentials: dict[str, str],
    ) -> dict[Any, Any]:
        raise NotImplementedError("Abstract method not implemented")

    def load_mapping_file(self, file_path: str, name: str) -> dict[Any, Any] | None:
        if not file_path:
            warning_message(
                f"You did not specify a {name} mapping file. "
                "If you want to run without, use '-w' flag (You probably don't)."
            )
            return None
        return self.get_mapping_file(file_path)

    def get_mapping_file(self, mapping_file_path: str) -> dict[Any, Any] | None:
        try:
            with open(mapping_file_path) as fobj:
                mapping_obj = json.load(fobj)

                if mapping_obj.get("from_env") != self.from_env:
                    warning_message(
                        f"From environment specified '{self.from_env}' does not equal from environment from file '{mapping_obj.get('from_env')}'."
                    )

                if mapping_obj.get("to_env") != self.to_env:
                    warning_message(
                        f"To environment specified '{self.to_env}' does not equal to environment from file '{mapping_obj.get('to_env')}'."
                    )

                mapping = {
                    res["from_id"]: {
                        "to_id": res.get("to_id"),
                        "error": res.get("error"),
                    }
                    for res in mapping_obj["results"]
                }
                return mapping
        except Exception:
            warning_message(f"Could not use '{mapping_file_path}'")
            return None

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument(
            "from_environment", help="Environment to migrate images from."
        )
        parser.add_argument("to_environment", help="Environment to migrate images to.")
        parser.add_argument(
            "--output-file", "-o", help="File to output results to. Formatted as json."
        )
        parser.add_argument(
            "--from-id",
            "-f",
            type=int,
            help="ID of image to start at (Inclusive). Defaults to the first image.",
        )
        parser.add_argument(
            "--to-id",
            "-t",
            type=int,
            help="ID of image to end at (Inclusive). Defaults to the last image.",
        )
        parser.add_argument(
            "--id",
            "-i",
            type=int,
            help="ID of image to import explicitly. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "--id-file",
            "-c",
            help="File with one id pr line to import from one environment to another.",
        )
        parser.add_argument(
            "--without-mapping-files",
            "-w",
            help="Skips converting the missing mapping files by not supplying the mapping file.",
            action="store_true",
        )

    def import_dumps(self, dumps: list[dict[Any, Any]]) -> list[Any]:
        # Fetching the credentials first is good so we don't need to fetch AWSCredentials for every call.
        with (
            AWSClient(self.from_env) as from_client,
            AWSClient(self.to_env) as to_client,
        ):
            from_environment_credentials = from_client.get_credentials()
            to_environment_credentials = to_client.get_credentials()

            def import_func(dump: dict[Any, Any]) -> dict[Any, Any]:
                return self.import_single_dump(
                    self.upload_cli,
                    dump,
                    from_environment_credentials,
                    to_environment_credentials,
                )

            # TODO: When draft-api doesn't have race conditions when creating articles
            # TODO: p = Pool(100)
            # TODO: results = p.map(import_func, dumps)
            results = list(map(import_func, dumps))
            return results

    def dump_good_file(self, id_mapping: list[Any], filename: str) -> None:
        obj = {"from_env": self.from_env, "to_env": self.to_env, "results": id_mapping}

        with open(filename, "w") as out_file:
            json.dump(obj, out_file)

    @staticmethod
    def post_domain_dump(
        api_cli: InternApiClientBase, old_id: int, new_dump: dict[Any, Any]
    ) -> dict[Any, Any]:
        posted = api_cli.post_dump(new_dump)
        if posted.status_code != 200:
            error_message(
                f"Posting updated domain for {old_id} failed with code: '{posted.status_code}'"
            )
            return {
                "from_id": old_id,
                "to_id": None,
                "error": {
                    "reason": f"Posting dump failed with code '{posted.status_code}'",
                    "body": posted.text,
                },
            }

        new_id = posted.json().get("id")
        milestone_message(f"Successfully imported dump {old_id} -> {new_id}")
        return {"from_id": old_id, "to_id": new_id}

    def start(self) -> None:
        explicit_ids = self.args.id

        if explicit_ids:
            info_message(
                f"Fetching only explicitly specified ids: [{','.join(map(str, explicit_ids))}]"
            )
            to_import = [self.dump_cli.get_single_dump(i) for i in explicit_ids]
        else:
            dumps = self.dump_cli.get_sorted_dump(page_size=100)

            if self.args.id_file:
                with open(self.args.id_file, "r") as id_file:
                    self.ids_in_file = list(map(int, id_file.read().splitlines()))

            to_import = list(filter(self.should_include_id, dumps))

            if self.ids_in_file:
                if len(self.ids_in_file) != len(to_import):
                    warning_message(
                        f"{len(self.ids_in_file)} was found in file, but {len(to_import)} was found in dump."
                    )

        imported = self.import_dumps(to_import)

        # Print errors
        for result in imported:
            err = result.get("error")
            if err:
                warning_message(f"Got error for {result.get('from_id')}:")
                pprint(result)

        if self.args.output_file:
            self.dump_good_file(imported, self.args.output_file)
