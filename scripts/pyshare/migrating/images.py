import string
import random

from .MigrateCommand import MigrateCommand
from ..ApiClients.ImageApiInternClient import ImageApiInternClient
from ..ApiClients.ImageApiClient import ImageApiClient
from ..ndla_utils import env_folders, info_message, error_message
from multiprocessing.dummy import Pool
from ..kubectl import ConfigMaps
from ..s3 import S3


def random_string(string_length=8):
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for i in range(string_length))


def with_extension(fn, ext):
    if not ext:
        return fn
    else:
        return f'{fn}.{ext}'


def get_extension(fn):
    splitted = fn.split('.')
    if len(splitted) < 2:
        return None
    return splitted[-1]


def get_unused_filename(s3_cli, extension):
        attempt = None
        while not attempt or s3_cli.file_exists(attempt):
            attempt = with_extension(random_string(15), extension)
        return attempt


class MigrateImages(MigrateCommand):
    from_env = None
    to_env = None

    def __init__(self, args):
        super().__init__(args)
        self.from_env = self.args.from_environment
        self.to_env = self.args.to_environment
        local_s3 = 'local.images.ndla'
        self.to_s3 = ConfigMaps(self.to_env).get_common_key('IMAGE_FILE_S3_BUCKET') or local_s3
        self.from_s3 = ConfigMaps(self.from_env).get_common_key('IMAGE_FILE_S3_BUCKET') or local_s3

    def should_include_id(self, image):
        image_id = image['id']
        should_include = True
        should_include &= not self.args.from_id or image_id >= self.args.from_id
        should_include &= not self.args.to_id or image_id <= self.args.to_id
        return should_include

    @staticmethod
    def help():
        return "Migrate images between environments"

    def import_single_dump(self, api_cli, from_s3_cli, to_s3_cli, dump):
        old_id = dump.get('id')
        imageUrl = dump.get('imageUrl')
        info_message(f"Importing dump {old_id} -> {imageUrl}")

        filename = imageUrl[1:] if imageUrl.startswith('/') else imageUrl
        downloaded = from_s3_cli.download_fileobj(filename)
        downloaded_content_type = from_s3_cli.get_object_meta(filename).get('ContentType')

        ext = get_extension(filename)
        new_filename = get_unused_filename(to_s3_cli, ext)
        to_s3_cli.upload_fileobj(new_filename, downloaded, downloaded_content_type)

        dump['imageUrl'] = new_filename
        posted = api_cli.post_dump(dump)
        if posted.status_code != 200:
            error_message(f"Posting updated domain for {dump.get('id', -1)} failed with code: '{posted.status_code}'")
            return old_id, None

        new_id = posted.json().get('id')
        return old_id, new_id

    def import_dumps(self, dumps):
        upload_cli = ImageApiInternClient(self.to_env)
        from_s3_cli = S3(self.from_s3, self.from_env)
        to_s3_cli = S3(self.to_s3, self.to_env)

        p = Pool(1000)
        ids = p.map(lambda dump: self.import_single_dump(upload_cli, from_s3_cli, to_s3_cli, dump), dumps)
        import pdb;pdb.set_trace()

    def start(self):
        dump_cli = ImageApiInternClient(self.from_env)

        images = dump_cli.get_sorted_dump()
        filtered = list(filter(self.should_include_id, images))

        self.import_dumps(filtered)

        return 0

    @staticmethod
    def add_args(parser):
        parser.description = MigrateImages.help()
        parser.add_argument("from_environment", help="Environment to migrate images from.")
        parser.add_argument("to_environment", help="Environment to migrate images to.")
        parser.add_argument("--dry-run", "-d", help="Don't modify anything", action="store_true")
        parser.add_argument("--output-file", "-o", help="File to output results to. Formatted as json.")
        parser.add_argument("--from-id", "-f", type=int, help="ID of image to start at (Inclusive). Defaults to the first image.")
        parser.add_argument("--to-id", "-t", type=int, help="ID of image to end at (Inclusive). Defaults to the last image.")

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders()
        )
