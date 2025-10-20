import json
import urllib.parse
from multiprocessing.pool import ThreadPool
from typing import Tuple, Any, cast
from argparse import Namespace, ArgumentParser

from PIL import Image, UnidentifiedImageError
from botocore.exceptions import ClientError
from tqdm import tqdm

from ..command import Command
from .db_util import _get_component_db_secrets, get_db_connection, DBSecret
from .. import ndla_settings as settings
from ..Terraform import TerraformOutput
from ..forward import forward_to_db
from ..ndla_utils import error_message, warning_message
from ..ndla_boto3 import AWSClient
from ..s3 import S3
from ..ssh_utils import DbTunnel, PortForward


class MigrateImageSizes(Command):
    env: str
    s3_client = None

    def __init__(self, args: Namespace):
        super().__init__(args)

        self.env = self.args.environment
        self.s3_bucket = self.__get_s3_bucket()

    def get_tunnel(self) -> PortForward | None:
        if self.env == settings.local_environment:
            return None

        return forward_to_db(self.env, "image-api", False, None, 0)

    @staticmethod
    def __get_db_secrets(component: str, env: str) -> DBSecret | None:
        if env == settings.local_environment:
            return DBSecret(
                schema=component.replace("-", "_"),
                database="postgres",
                host="localhost",
                port="5432",
                master_username="postgres",
                master_password="hemmelig",
                api_username="postgres",
                api_password="hemmelig",
            )
        else:
            return _get_component_db_secrets(env, component)

    def build_image_key(self, image_url: str) -> str:
        while len(image_url) > 1 and image_url[0] == "/":
            image_url = image_url[1:]

        return urllib.parse.unquote(image_url)

    def add_image_size(
        self,
        schema: str,
        cur: Any,
        con: Any,
        row: Tuple[Any, ...],
        size: Tuple[int, int],
    ) -> None:
        image_id = row[0]
        new_document = row[1]
        new_document["imageDimensions"] = {"width": size[0], "height": size[1]}

        cur.execute(
            f"UPDATE {schema}.imagemetadata SET metadata=%s WHERE id=%s",
            (json.dumps(new_document), image_id),
        )

        con.commit()

    def handle_image(
        self, schema: str, cur: Any, con: Any, row: Tuple[Any, ...]
    ) -> None:
        image_id = row[0]
        image_key = self.build_image_key(row[1]["imageUrl"])
        skip_image = True
        try:
            row[1]["imageDimensions"]
        except KeyError:
            # No dimensions
            skip_image = False
        if not skip_image:
            try:
                with AWSClient(self.env) as aws_client:
                    s3client = S3(aws_client, self.s3_bucket)
                    image = s3client.download_fileobj(image_key)
                    pillow_image = Image.open(image)
                    size = pillow_image.size
                    if len(size) == 2:
                        self.add_image_size(schema, cur, con, row, size)
                    else:
                        warning_message(
                            f"Could not derive size from id '{image_id}': '{image_key}', this is weird :^)"
                        )
            except ClientError as ce:
                error_message(
                    f"Something went wrong when fetching id '{image_id}': '{image_key}': {ce}"
                )
            except UnidentifiedImageError as uie:
                warning_message(
                    f"Pillow could not open image '{image_id}' ('{image_key}'), maybe an svg?: {uie}"
                )
            except Exception as e:
                error_message(
                    f"Unexpected error when downloading or parsing id '{image_id}' ({image_key}): {e}"
                )

    def iterate_images(
        self, host: str, port: int, db: str, schema: str, username: str, password: str
    ) -> None:
        con, cur = get_db_connection(host, port, db, username, password)
        update_cursor = con.cursor()

        cur.execute(
            f"SELECT count(*) from {schema}.imagemetadata where metadata is not NULL;"
        )
        count = cur.fetchone()[0]

        cur.execute(
            f"SELECT id, metadata from {schema}.imagemetadata where metadata is not NULL ORDER BY id;"
        )

        def func(r: Tuple[Any, ...]) -> None:
            self.handle_image(schema, update_cursor, con, r)

        p = ThreadPool(20)
        list(tqdm(p.imap(func, cur), total=count))

    def __get_s3_bucket(self) -> str:
        if self.env == settings.local_environment:
            return "local.images.ndla"
        tf_out = TerraformOutput(self.env)
        return cast(str, tf_out.get("image-api-s3-bucket-name"))

    def start(self) -> None:
        db_secrets = self.__get_db_secrets("image-api", self.env)
        if db_secrets:
            with DbTunnel(self.env, "image-api", db_secrets) as tunnel:
                self.iterate_images(
                    tunnel.local_bind_address,
                    tunnel.local_bind_port,
                    db_secrets.database,
                    db_secrets.schema,
                    db_secrets.master_username,
                    db_secrets.master_password,
                )

    @staticmethod
    def help() -> str:
        return "Adds image dimensions to database metadata based on what exists in S3"

    @staticmethod
    def add_args(parser: ArgumentParser) -> None:
        parser.add_argument("environment", help="Environment to reprocess")
        parser.description = MigrateImageSizes.help()
