import urllib.parse
from typing import Dict, Tuple

from botocore.exceptions import ClientError
from .migrate_base import MigrateContentBase, get_extension
from .MigrateCommand import MigrateCommand
from .. import ndla_settings as settings
from ..Terraform import TerraformOutput
from ..forward import forward_to_db
from ..ssh_utils import DbTunnel
from ..ApiClients.ImageApiInternClient import ImageApiInternClient
from ..ndla_utils import env_folders, milestone_message, error_message, warning_message, info_message
from ..s3 import S3
from .db import _get_component_db_secrets, db_schema_lock, db_schema_unlock, get_db_connection
from PIL import Image
import json


class MigrateImageSizes(MigrateCommand):
    env = None
    s3_client = None

    def __init__(self, args):
        super().__init__(args)

    def get_tunnel(self):
        if self.env == settings.local_environment:
            return

        return forward_to_db(self.env, "image-api", False, None, 0)

    @staticmethod
    def __get_db_secrets(component, env):
        if env == settings.local_environment:
            return {
                'schema': component.replace('-', '_'),
                'database': 'postgres',
                'host': 'localhost',
                'port': '5432',
                'master_username': 'postgres',
                'master_password': 'hemmelig',
                'api_username': 'postgres',
                'api_password': 'hemmelig'
            }
        else:
            return _get_component_db_secrets(env, component)

    def build_image_key(self, image_url: str) -> str:
        while len(image_url) > 1 and image_url[0] == '/':
            image_url = image_url[1:]

        return urllib.parse.unquote(image_url)

    def add_image_size(self, schema: str, cur, con, row, size: Tuple[int, int]):
        new_cur = con.cursor()
        image_id = row[0]
        new_document = row[1]
        new_document['imageDimensions'] = {
            'width': size[0],
            'height': size[1]
        }

        new_cur.execute(f"UPDATE {schema}.imagemetadata SET metadata=%s WHERE id=%s", (json.dumps(new_document), image_id))
        con.commit()
        info_message(f"Updated: {image_id} with size: {size}")

    def handle_image(self, schema: str, cur, con, row):
        image_key = self.build_image_key(row[1]['imageUrl'])
        image_id = row[0]
        try:
            image = self.s3_client.download_fileobj(image_key)
            pillow_image = Image.open(image)
            size = pillow_image.size
            if len(size):
                self.add_image_size(schema, cur, con, row, size)
            else:
                warning_message(f"Could not derive size from id '{image_id}': '{image_key}', could be a svg?")
        except ClientError as ce:
            error_message(f"Something went wrong when fetching id '{image_id}': '{image_key}': {ce}")

    def iterate_images(self, host: str, port: int, db: str, schema: str, username: str, password: str) -> None:
        con, cur = get_db_connection(host, port, db, username, password)

        cur.execute(f"SELECT id, metadata from {schema}.imagemetadata where metadata is not NULL;")
        for image_row in cur:
            self.handle_image(schema, cur, con, image_row)

    def __get_s3_bucket(self) -> str:
        if self.env == settings.local_environment:
            return "local.images.ndla"
        tf_out = TerraformOutput(self.env)
        return tf_out.get("image-api-s3-bucket-name")

    def start(self) -> None:
        self.env = self.args.environment

        s3_bucket = self.__get_s3_bucket()
        self.s3_client = S3(s3_bucket, self.env)

        db_secrets = self.__get_db_secrets('image-api', self.env)
        with DbTunnel(self.env, 'image-api', db_secrets) as tunnel:
            self.iterate_images(
                tunnel.local_bind_address,
                tunnel.local_bind_port,
                db_secrets['database'],
                db_secrets['schema'],
                db_secrets['master_username'],
                db_secrets['master_password']
            )

    @staticmethod
    def help():
        return "Adds image dimensions to database meta"

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="Environment to reprocess")
        parser.description = MigrateImageSizes.help()

    @staticmethod
    def completion():
        return (env_folders())
