import os
import json
from .migrate_base import MigrateContentBase, get_extension
from ..ApiClients.ConceptApiClient import ConceptInternClient
from ..ndla_utils import env_folders, milestone_message, warning_message, error_message


class MigrateConcepts(MigrateContentBase):
    from_env = None
    to_env = None
    image_mapping = {}

    def __init__(self, args):
        super().__init__(args)
        self.dump_cli = ConceptInternClient(self.from_env)
        self.upload_cli = ConceptInternClient(self.to_env)

    @staticmethod
    def help():
        return "Migrate concepts between environments"

    def start(self):
        image_file = self.args.image_mapping_file
        if not image_file and not self.args.without_image_mapping_file:
            error_message(
                "You did not specify a image mapping file. "
                "If you want to run without, use '-w' flag (You probably don't)."
            )
            return
        elif not self.args.without_image_mapping_file and not os.path.exists(image_file):
            error_message("Could not find specified image mapping file.")
            return
        elif not self.args.without_image_mapping_file and os.path.exists(image_file):
            with open(image_file) as image_fobj:
                mapping_obj = json.load(image_fobj)

                if mapping_obj.get('from_env') != self.from_env:
                    warning_message(
                        f"From environment specified '{self.from_env}' does not equal from environment from file '{mapping_obj.get('from_env')}'.")

                if mapping_obj.get('to_env') != self.to_env:
                    warning_message(
                        f"To environment specified '{self.to_env}' does not equal to environment from file '{mapping_obj.get('to_env')}'.")

            self.image_mapping = {
                img['from_id']: {
                    'to_id': img.get('to_id'),
                    'error': img.get('error')
                }
                for img in mapping_obj['results']
            }

        super().start()

    @staticmethod
    def delete_empty_images(meta_images):
        def delete_empty_image(img):
            has_id = img.get('imageId')
            has_alt = img.get('altText')
            should_keep = has_id and has_alt
            return should_keep

        return list(filter(delete_empty_image, meta_images))

    def convert_meta_images(self, dump):
        old_dump_id = dump.get('id')

        # No reason to keep metaImages that doesn't have id or alttext
        tmp_meta_images = self.delete_empty_images(dump.get('metaImages', []))

        for metaImage in tmp_meta_images:
            try:
                img_id = int(metaImage.get('imageId'))
                new_img = self.image_mapping.get(img_id, {})
                if new_img.get('error'):
                    return None, {
                        'from_id': old_dump_id,
                        'error': {
                            'reason': ''
                        }
                    }

                metaImage['imageId'] = str(new_img.get('to_id', img_id))

            except Exception as e:
                return None, {
                    'from_id': old_dump_id,
                    'error': {
                        'reason': f'Converting metaImage \'{json.dumps(metaImage)}\' failed with exception: \'{e.__repr__()}\''
                    }
                }

        dump['metaImage'] = tmp_meta_images
        return dump, None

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
            tmp_dump, error = self.convert_meta_images(dump)
            new_dump = self.convert_status(tmp_dump)
            if error:
                error_message(
                    f"Failed importing dump {old_id} because we encountered error '{json.dumps(error)}' when converting meta images.")
                return error

            posted = api_cli.post_dump(new_dump)
            if posted.status_code != 200:
                error_message(
                    f"Posting updated domain for {old_id} failed with code: '{posted.status_code}'")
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
        MigrateContentBase.add_args(parser)
        parser.add_argument(
            "image_mapping_file",
            help="Path to mapping file that includes mapping from old imageId to new imageId to use for meta images.",
            nargs='?'
        )
        parser.add_argument(
            "--without-image-mapping-file",
            "-w",
            help="Skips converting imageIds by not supplying the mapping file."
        )
        parser.description = MigrateConcepts.help()

    @staticmethod
    def completion():
        return (
            env_folders(),
            env_folders(),
            []
        )
