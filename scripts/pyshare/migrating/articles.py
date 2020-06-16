import json
import os

from .migrate_base import MigrateContentBase
from ..ApiClients.DraftApiClient import DraftApiInternClient
from ..ndla_utils import env_folders, warning_message, error_message, fail_with_message
from bs4 import BeautifulSoup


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

    def get_mapping_file(self, mapping_file_path):
        try:
            with open(mapping_file_path) as fobj:
                mapping_obj = json.load(fobj)

                if mapping_obj.get('from_env') != self.from_env:
                    warning_message(
                        f"From environment specified '{self.from_env}' does not equal from environment from file '{mapping_obj.get('from_env')}'.")

                if mapping_obj.get('to_env') != self.to_env:
                    warning_message(
                        f"To environment specified '{self.to_env}' does not equal to environment from file '{mapping_obj.get('to_env')}'.")

                mapping = {
                    res['from_id']: {
                        'to_id': res.get('to_id'),
                        'error': res.get('error')
                    } for res in mapping_obj['results']
                }
                return mapping
        except:
            warning_message(f"Could not use '{mapping_file_path}'")
            return None

    def load_mapping_file(self, file_path, name):
        if not file_path:
            fail_with_message(
                f"You did not specify a {name} mapping file. "
                "If you want to run without, use '-w' flag (You probably don't)."
            )
        else:
            return self.get_mapping_file(file_path)

    def start(self):
        image_file = self.args.image_mapping_file
        audio_file = self.args.audio_mapping_file
        concept_file = self.args.concept_mapping_file
        skip_missing_files = self.args.without_mapping_files

        self.audio_mapping = self.load_mapping_file(audio_file, 'audio')
        self.concept_mapping = self.load_mapping_file(concept_file, 'concept')
        self.image_mapping = self.load_mapping_file(image_file, 'image')

        all_mappings_ok = bool(self.audio_mapping) and bool(self.concept_mapping) and bool(self.image_mapping)

        if not skip_missing_files and not all_mappings_ok:
            return

        super().start()

    def convert_embeds(self, dump):
        contents = dump.get('content', [])
        visual_elements = dump.get('visualElement', [])

        new_contents = []
        new_visual_elements = []

        for c in contents:
            converted, err = self.convert_embed_string(c.get('content', ''))
            if err:
                return None, err

            new_contents.append({
                **c,
                'content': converted
            })

        for v in visual_elements:
            converted, err = self.convert_embed_string(v.get('resource', ''))
            if err:
                return None, err

            new_visual_elements.append({
                **v,
                'resource': converted
            })

        dump['content'] = new_contents
        dump['visualElement'] = new_visual_elements

        return dump, None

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

    def convert_embed_string(self, html_string):
        html = BeautifulSoup(
            html_string,
            "html.parser"
        )

        errors = list(filter(None, [
            self.replace_embeds_for_query(html, "embed[data-resource='audio']", self.audio_mapping),
            self.replace_embeds_for_query(html, "embed[data-resource='concept']", self.concept_mapping),
            self.replace_embeds_for_query(html, "embed[data-resource='image']", self.image_mapping)
        ]))
        err = next(iter(errors), None)

        if err:
            return None, err
        return str(html), None

    def replace_embeds_for_query(self, html, query, mapping):
        embeds = html.select(query)
        for embed in embeds:
            err = self.replace_embed_id(embed, mapping)
            if err:
                return err

    def replace_embed_id(self, embed, mapping):
        """
        Mutates embed using the provided mapping dict
        Returns `None` on success and an error dict on error.
        """
        for id_field in ['data-resource-id', 'data-resource_id']:
            if embed.get(id_field):
                new_id, error = self.convert_id(embed.get(id_field), mapping, embed)
                if error:
                    return error
                embed[id_field] = new_id

    def convert_id(self, id_to_convert, mapping, embed):
        new_id_obj = mapping.get(int(id_to_convert), {})
        err = new_id_obj.get('error')
        if err:
            warning_message(f"Converting id had error {json.dumps(err)}")
            return None, err
        else:
            return new_id_obj.get('to_id', id_to_convert), None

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
            dump_with_converted_embeds, embed_error = self.convert_embeds(dump)
            if embed_error:
                error_message(
                    f"Failed importing dump {old_id} because we encountered error '{json.dumps(embed_error)}' when converting meta images.")
                return embed_error

            dump_with_converted_metaimage, metaimage_error = self.convert_meta_images(dump_with_converted_embeds)
            if metaimage_error:
                error_message(
                    f"Failed importing dump {old_id} because we encountered error '{json.dumps(metaimage_error)}' when converting meta images.")
                return metaimage_error

            final_dump = self.convert_status(dump_with_converted_metaimage)

            return self.post_domain_dump(api_cli, old_id, final_dump)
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
