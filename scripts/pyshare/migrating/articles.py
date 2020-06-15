import json
import os

from .migrate_base import MigrateContentBase
from ..ApiClients.DraftApiClient import DraftApiInternClient
from ..ndla_utils import env_folders, warning_message, error_message


class MigrateArticles(MigrateContentBase):
    from_env = None
    to_env = None

    audio_mapping = {}
    concept_mapping = {}
    image_mapping = {}

    def __init__(self, args):
        super().__init__(args)
        self.dump_cli = DraftApiInternClient(self.from_env)
        self.upload_cli = DraftApiInternClient(self.to_env)

    @staticmethod
    def help():
        return "Migrate articles between environments"

    def start(self):
        image_file = self.args.image_mapping_file
        audio_file = self.args.audio_mapping_file
        concept_file = self.args.concept_mapping_file

        if not self.args.without_mapping_files:
            missing_file = False
            if not audio_file:
                error_message(
                    "You did not specify a audio mapping file. "
                    "If you want to run without, use '-w' flag (You probably don't)."
                )
                missing_file = True
            if not concept_file:
                error_message(
                    "You did not specify a concept mapping file. "
                    "If you want to run without, use '-w' flag (You probably don't)."
                )
                missing_file = True
            if not image_file:
                error_message(
                    "You did not specify a image mapping file. "
                    "If you want to run without, use '-w' flag (You probably don't)."
                )
                missing_file = True
            if not os.path.exists(audio_file):
                error_message("Could not find specified audio mapping file.")
                missing_file = True
            if not os.path.exists(concept_file):
                error_message("Could not find specified concept mapping file.")
                missing_file = True
            if not os.path.exists(image_file):
                error_message("Could not find specified image mapping file.")
                missing_file = True

            if missing_file:
                return
            # TODO: Generic mapping file resolving
        # elif not self.args.without_image_mapping_file and os.path.exists(image_file):
        #     with open(image_file) as image_fobj:
        #         mapping_obj = json.load(image_fobj)

                # if mapping_obj.get('from_env') != self.from_env:
                #     warning_message(
                #         f"From environment specified '{self.from_env}' does not equal from environment from file '{mapping_obj.get('from_env')}'.")

                # if mapping_obj.get('to_env') != self.to_env:
                #     warning_message(
                #         f"To environment specified '{self.to_env}' does not equal to environment from file '{mapping_obj.get('to_env')}'.")

            # self.image_mapping = {
            #     img['from_id']: {
            #         'to_id': img.get('to_id'),
            #         'error': img.get('error')
            #     }
            #     for img in mapping_obj['results']
            # }

        super().start()

    def convert_embeds(self, dump):
        return dump

    @staticmethod
    def convert_status(dump):
        status = dump.get('status', {})
        cur_status = status.get('current', 'DRAFT')
        status['current'] = 'QUALITY_ASSURED' if cur_status == 'PUBLISHED' else cur_status
        status['other'] = list(filter(lambda s: s != 'PUBLISHED', status.get('other', [])))
        dump['status'] = status

        return dump

    def import_single_dump(self, api_cli, dump, from_aws_credentials, to_aws_credentials):
        old_id = dump.get('id')

        try:
            tmp_dump, error = self.convert_embeds(dump)
            new_dump = self.convert_status(tmp_dump)
            if error:
                error_message(
                    f"Failed importing dump {old_id} because we encountered error '{json.dumps(error)}' when converting meta images.")
                return error

            return #self.post_domain_dump(api_cli, old_id, new_dump)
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
        MigrateContentBase.add_args(parser)
        parser.add_argument(
            "audio_mapping_file",
            help="Path to mapping file that includes mapping from old audioId to new audioId to use for embedded audios.",
            nargs='?'
        )
        parser.add_argument(
            "concept_mapping_file",
            help="Path to mapping file that includes mapping from old conceptId to new conceptId to use for embedded concepts.",
            nargs='?'
        )
        parser.add_argument(
            "image_mapping_file",
            help="Path to mapping file that includes mapping from old imageId to new imageId to use for embedded images.",
            nargs='?'
        )
        parser.add_argument(
            "--without-mapping-files",
            "-w",
            help="Skips converting the missing mapping files by not supplying the mapping file.",
            action='store_true'
        )
        parser.description = MigrateArticles.help()

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders(),
            []
        )
