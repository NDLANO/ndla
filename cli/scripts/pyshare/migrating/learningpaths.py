import argparse
import json
from typing import Any

from ..ApiClients.ApiClientBase import InternApiClientBase
from ..ApiClients.LearningpathInternApiClient import LearningpathInternApiClient
from ..ndla_boto3 import AWSClient
from ..ndla_utils import error_message, warning_message
from .migrate_base import MigrateContentBase


class MigrateLearningpaths(MigrateContentBase):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.image_mapping: dict[Any, Any] = {}
        self.article_mapping: dict[Any, Any] = {}
        self.dump_cli = LearningpathInternApiClient(self.from_env)
        self.upload_cli = LearningpathInternApiClient(self.to_env)

    @staticmethod
    def help() -> str:
        return "Migrate learningpaths between environments"

    def start(self) -> None:
        article_file = self.args.article_mapping_file
        image_file = self.args.image_mapping_file

        self.article_mapping = self.load_mapping_file(article_file, "article") or {}
        self.image_mapping = self.load_mapping_file(image_file, "image") or {}
        skip_missing_files = self.args.without_mapping_files

        if (
            not skip_missing_files
            and not bool(self.image_mapping)
            and not bool(self.article_mapping)
        ):
            return

        super().start()

    def convert_cover_photo(
        self, dump: dict[Any, Any]
    ) -> tuple[dict[Any, Any] | None, dict[Any, Any] | None]:
        old_dump_id = dump.get("id")
        existing_cover_id = dump.get("coverPhotoId")

        if existing_cover_id:
            try:
                img_id = int(existing_cover_id)
                new_img = self.image_mapping.get(img_id, {})
                if new_img.get("error"):
                    return None, {"from_id": old_dump_id, "error": new_img.get("error")}

                new_cover_id = str(new_img.get("to_id", existing_cover_id))
                dump["coverPhotoId"] = new_cover_id
                return dump, None
            except ValueError:
                return dump, None
        else:
            return dump, None

    def convert_learningstep_articles(
        self, dump: dict[Any, Any]
    ) -> tuple[dict[Any, Any], dict[Any, Any] | None]:
        for step in dump.get("learningsteps", []):
            for embed in step.get("embedUrl", []):
                original_url = embed.get("url")
                if original_url:
                    try:
                        split = original_url.split("/")
                        if split[-2] == "article":
                            try:
                                old_id = int(split[-1])

                                new_article = self.article_mapping.get(old_id, {})
                                if new_article.get("error"):
                                    warning_message(
                                        f"ERROR with converted article {new_article} in step {step}"
                                    )
                                    continue

                                new_article_id = str(new_article.get("to_id", old_id))
                                split[-1] = new_article_id
                                new_url = "/".join(split)
                                embed["url"] = new_url

                            except ValueError:
                                warning_message(f"Could not get id from {original_url}")
                                continue
                    except IndexError:
                        continue

        return dump, None

    def import_single_dump(
        self,
        api_cli: InternApiClientBase,
        dump: dict[Any, Any],
        from_aws_client: AWSClient,
        to_aws_client: AWSClient,
    ) -> dict[Any, Any]:
        old_id = int(dump["id"])

        try:
            error = None

            tmp_dump, error = self.convert_cover_photo(dump)
            if error:
                error_message(
                    f"Failed importing dump {old_id} because we encountered error '{json.dumps(error)}' when converting cover images."
                )
                return error

            tmp_dump, error = self.convert_learningstep_articles(tmp_dump or {})
            if error:
                error_message(
                    f"Failed importing dump {old_id} because we encountered error '{json.dumps(error)}' when converting learningstep articles."
                )
                return error

            new_dump = tmp_dump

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
        parser.add_argument(
            "article_mapping_file",
            help="Path to mapping file that includes mapping from old articleId to new articleId to use for articles.",
            nargs="?",
        )
        parser.description = MigrateLearningpaths.help()
