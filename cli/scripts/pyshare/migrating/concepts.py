import argparse
import json
from typing import Any

from ..ApiClients.ApiClientBase import InternApiClientBase
from ..ApiClients.ConceptApiClient import ConceptInternClient
from ..ndla_boto3 import AWSClient
from ..ndla_utils import error_message
from .migrate_base import MigrateContentBase


class MigrateConcepts(MigrateContentBase):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.image_mapping: dict[Any, Any] = {}
        self.dump_cli = ConceptInternClient(self.from_env)
        self.upload_cli = ConceptInternClient(self.to_env)

    @staticmethod
    def help() -> str:
        return "Migrate concepts between environments"

    def start(self) -> None:
        image_file = self.args.image_mapping_file
        self.image_mapping = self.load_mapping_file(image_file, "image") or {}
        skip_missing_files = self.args.without_mapping_files

        if not skip_missing_files and not bool(self.image_mapping):
            return

        super().start()

    @staticmethod
    def delete_empty_images(meta_images: list[Any]) -> list[Any]:
        def delete_empty_image(img: dict[Any, Any]) -> bool:
            has_id = bool(img.get("imageId"))
            has_alt = bool(img.get("altText"))
            should_keep = has_id or has_alt
            return should_keep

        return list(filter(delete_empty_image, meta_images))

    def convert_meta_images(
        self, dump: dict[Any, Any]
    ) -> tuple[dict[Any, Any] | None, dict[Any, Any] | None]:
        old_dump_id = dump.get("id")

        # No reason to keep metaImages that doesn't have id or alttext
        tmp_meta_images = self.delete_empty_images(dump.get("metaImages", []))

        for metaImage in tmp_meta_images:
            try:
                try:
                    img_id: int | str = int(metaImage.get("imageId"))
                except ValueError:
                    img_id = ""
                new_img = self.image_mapping.get(img_id, {})
                if new_img.get("error"):
                    return None, {"from_id": old_dump_id, "error": {"reason": ""}}

                metaImage["imageId"] = str(new_img.get("to_id", img_id))

            except Exception as e:  # noqa: BLE001
                return None, {
                    "from_id": old_dump_id,
                    "error": {
                        "reason": f"Converting metaImage '{json.dumps(metaImage)}' failed with exception: '{e.__repr__()}'"
                    },
                }

        dump["metaImage"] = tmp_meta_images
        return dump, None

    @staticmethod
    def convert_status(dump: dict[Any, Any]) -> dict[Any, Any]:
        status = dump.get("status", {})
        cur_status = status.get("current", "DRAFT")
        status["current"] = (
            "QUALITY_ASSURED" if cur_status == "PUBLISHED" else cur_status
        )
        status["other"] = list(
            filter(lambda s: s != "PUBLISHED", status.get("other", []))
        )
        dump["status"] = status

        return dump

    def import_single_dump(
        self,
        api_cli: InternApiClientBase,
        dump: dict[Any, Any],
        from_aws_client: AWSClient,
        to_aws_client: AWSClient,
    ) -> dict[Any, Any]:
        old_id = int(dump["id"])

        try:
            tmp_dump, error = self.convert_meta_images(dump)
            new_dump = self.convert_status(tmp_dump or {})
            if error:
                error_message(
                    f"Failed importing dump {old_id} because we encountered error '{json.dumps(error)}' when converting meta images."
                )
                return error

            return self.post_domain_dump(api_cli, old_id, new_dump)
        except Exception as e:  # noqa: BLE001
            error_message(
                f"Failed importing dump {old_id} because of exception '{e.__repr__()}..."
            )
            return {
                "from_id": old_id,
                "error": {"reason": f"Exception '{e.__repr__()}' was thrown."},
            }

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        MigrateContentBase.add_args(parser)
        parser.add_argument(
            "image_mapping_file",
            help="Path to mapping file that includes mapping from old imageId to new imageId to use for meta images.",
            nargs="?",
        )
        parser.description = MigrateConcepts.help()
