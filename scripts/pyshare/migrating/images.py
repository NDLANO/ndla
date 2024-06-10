import argparse
import urllib.parse
from typing import cast, Any

from .migrate_base import MigrateContentBase, get_extension
from ..ApiClients.ApiClientBase import InternApiClientBase
from ..ApiClients.ImageApiInternClient import ImageApiInternClient
from ..ndla_utils import error_message
from ..s3 import S3


class MigrateImages(MigrateContentBase):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args, "IMAGE_FILE_S3_BUCKET", "local.images.ndla")
        self.dump_cli = ImageApiInternClient(self.from_env)
        self.upload_cli = ImageApiInternClient(self.to_env)

    @staticmethod
    def help() -> str:
        return "Migrate images between environments"

    def import_single_dump(
        self,
        api_cli: InternApiClientBase,
        dump: dict[Any, Any],
        from_aws_credentials: dict[str, str],
        to_aws_credentials: dict[str, str],
    ) -> dict[Any, Any]:
        old_id = int(dump["id"])

        try:
            from_cli = S3(
                self.from_s3, self.from_env, aws_credentials=from_aws_credentials
            )
            to_cli = S3(self.to_s3, self.to_env, aws_credentials=to_aws_credentials)

            with to_cli as to_s3_cli, from_cli as from_s3_cli:
                dump_image_files = dump.get("images", [])
                new_image_file_datas = []
                for image_file_data in dump_image_files:
                    dump_url = image_file_data.get("fileName")
                    image_url = urllib.parse.unquote(dump_url)
                    filename = image_url[1:] if image_url.startswith("/") else image_url
                    downloaded = from_s3_cli.download_fileobj(filename)
                    downloaded_content_type = cast(
                        str, from_s3_cli.get_object_meta(filename).get("ContentType")
                    )

                    ext = get_extension(filename)
                    new_filename = to_s3_cli.get_unused_filename(ext)
                    to_s3_cli.upload_fileobj(
                        new_filename, downloaded, downloaded_content_type
                    )
                    image_file_data["fileName"] = new_filename
                    new_image_file_datas.append(image_file_data)
                dump["images"] = new_image_file_datas
                return self.post_domain_dump(api_cli, old_id, dump)
        except Exception as e:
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
        parser.description = MigrateImages.help()
