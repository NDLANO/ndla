import urllib.parse

from .migrate_base import MigrateContentBase, get_extension
from ..ApiClients.ImageApiInternClient import ImageApiInternClient
from ..ndla_utils import env_folders, milestone_message, error_message
from ..s3 import S3


class MigrateImages(MigrateContentBase):
    from_env = None
    to_env = None

    def __init__(self, args):
        super().__init__(args, 'IMAGE_FILE_S3_BUCKET', 'local.images.ndla')
        self.dump_cli = ImageApiInternClient(self.from_env)
        self.upload_cli = ImageApiInternClient(self.to_env)

    @staticmethod
    def help():
        return "Migrate images between environments"

    def import_single_dump(self, api_cli, dump, from_aws_credentials, to_aws_credentials):
        old_id = dump.get('id')

        try:
            from_s3_cli = S3(self.from_s3, self.from_env, aws_credentials=from_aws_credentials)
            to_s3_cli = S3(self.to_s3, self.to_env, aws_credentials=to_aws_credentials)

            image_url = urllib.parse.unquote(dump.get('imageUrl'))

            filename = image_url[1:] if image_url.startswith('/') else image_url
            downloaded = from_s3_cli.download_fileobj(filename)
            downloaded_content_type = from_s3_cli.get_object_meta(filename).get('ContentType')

            ext = get_extension(filename)
            new_filename = to_s3_cli.get_unused_filename(ext)
            to_s3_cli.upload_fileobj(new_filename, downloaded, downloaded_content_type)

            dump['imageUrl'] = new_filename
            posted = api_cli.post_dump(dump)
            if posted.status_code != 200:
                error_message(
                    f"Posting updated domain for {dump.get('id', -1)} failed with code: '{posted.status_code}'")
                return {
                    'from_id': old_id,
                    'to_id': None,
                    'error': {
                        'reason': f'Posting dump failed with code \'{posted.status_code}\'',
                        'body': posted.text
                    }
                }

            new_id = posted.json().get('id')
            milestone_message(f"Successfully imported dump {old_id} -> {new_id}")
            return {'from_id': old_id, 'to_id': new_id}
        except Exception as e:
            error_message(f"Failed importing dump {old_id} because of exception '{e.__repr__()}...")
            return {
                'from_id': old_id,
                'error': {
                    'reason': f'Exception \'{e.__repr__()}\' was thrown.'

                }
            }

    @staticmethod
    def add_args(parser):
        parser.description = MigrateImages.help()
        parser.add_argument("from_environment", help="Environment to migrate images from.")
        parser.add_argument("to_environment", help="Environment to migrate images to.")
        parser.add_argument("--dry-run", "-d", help="Don't modify anything", action="store_true")
        parser.add_argument("--output-file", "-o", help="File to output results to. Formatted as json.")
        parser.add_argument("--from-id", "-f", type=int,
                            help="ID of image to start at (Inclusive). Defaults to the first image.")
        parser.add_argument("--to-id", "-t", type=int,
                            help="ID of image to end at (Inclusive). Defaults to the last image.")
        parser.add_argument("--id", "-i", type=int,
                            help="ID of image to import explicitly. Can be specified multiple times.", action='append')

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders()
        )
