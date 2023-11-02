import csv
import sys
import json
import requests

from ..command import Command
from ..ApiClients.ConceptApiClient import ConceptApiClient
from ..ApiClients.DraftApiClient import DraftApiClient
from ..ndla_utils import env_folders, warning_message, milestone_message, fail_with_message

expected_glosses_headers = ['Oppslagsord', 'Ordklasse', 'Oversettelse bokmål', 'Oversettelse nynorsk', 'Bøyning',
                            'Lenke til lydfil']
expected_examples_headers = ['Oppslagsord', 'Eksempel', 'Oversettelse']

wordclass_mapping: dict[str, str] = {
    'substantiv': 'noun',
    'uttrykk': 'expression',
    'preposisjon': 'preposition',
    'konjunksjon': 'conjunction',
    'adjektiv': 'adjective',
    'subjunksjon': 'subordinating-conjunction',
    'adverb': 'adverb',
    'verb': 'verb'
}


def convert_word_class(ordklasse: str) -> str:
    return wordclass_mapping[ordklasse]


def import_gloss(env, gloss_dict, language):
    concept_api = ConceptApiClient(env)
    draft_api = DraftApiClient(env)

    gloss_ids = []
    for gloss_name, gloss in gloss_dict.items():
        new_concept = {
            'language': 'nb',
            'title': gloss['translation_nb'],
            'content': ' ',
            'conceptType': 'gloss',
            'responsibleId': 'SYSTEM-TEMP',
            'glossData': {
                'gloss': gloss_name,
                'wordClass': gloss['wordClass'],
                'originalLanguage': gloss['originalLanguage'],
                'transcriptions': {},
                'examples': gloss['examples']
            }
        }
        res = concept_api.create_concept(new_concept)
        if res.status_code != 201:
            print(f"Creation failed with '{res.text}'...")

        inserted_id = res.json().get('id')
        if not inserted_id:
            print(f"Getting id failed...")

        updated_concept = {
            'language': 'nn',
            'title': gloss['translation_nn'],
            'content': ' ',
            'conceptType': 'gloss',
            'glossData': {
                'gloss': gloss_name,
                'wordClass': gloss['wordClass'],
                'originalLanguage': gloss['originalLanguage'],
                'transcriptions': {},
                'examples': gloss['examples']
            }

        }
        res = concept_api.update_concept(inserted_id, updated_concept)
        if res.status_code != 200:
            print(f"Updating failed with '{res.text}'...")

        res = concept_api.update_status(inserted_id, 'PUBLISHED')
        if res.status_code != 200:
            print(f"Publishing failed with '{res.text}'...")
        milestone_message(f"Imported '{gloss_name}' with id {inserted_id}")
        gloss_ids.append(inserted_id)
    
    # Create article with embeds
    embeds = ""
    for id in gloss_ids:
        embeds = embeds + f"<ndlaembed data-resource='concept' data-type='block' data-content-id='{id}'></ndlaembed>"
    new_article = {
        'language': 'nb',
        'title': f'imported {language}',
        'articleType': 'standard',
        'responsibleId': 'SYSTEM-TEMP',
        'content': f'<section>{embeds}</section>'
    }

    res = draft_api.create_article(new_article)
    if res.status_code != 201:
        print(f"Creation failed with '{res.text}'...")
    
    inserted_id = res.json().get('id')
    if not inserted_id:
        print(f"Getting id of article failed...")
    
    milestone_message(f"Created article with id {inserted_id}")


def parse_csv_list(examples_csv_file, gloss_csv_file, language):
    with open(gloss_csv_file) as glfile, open(examples_csv_file) as exfile:
        (glosses, examples) = csv.reader(glfile), csv.reader(exfile)

        glosses_headers = next(glosses, None)
        examples_headers = next(examples, None)

        if glosses_headers[:len(expected_glosses_headers)] != expected_glosses_headers:
            fail_with_message(f"f{gloss_csv_file} did not have expected headers, quitting...")

        if examples_headers[:len(expected_examples_headers)] != expected_examples_headers:
            fail_with_message(f"{examples_csv_file} did not have expected headers, quitting...")

        milestone_message("CSV headers matches, moving on...")

        gloss_dict = {}
        for gloss in glosses:
            name = gloss[0]
            if not name:
                continue

            gloss_dict[name] = {
                "gloss": name,
                "originalWordClass": gloss[1],
                "wordClass": convert_word_class(gloss[1]),
                "originalLanguage": language,
                "translation_nb": gloss[2] or None,
                "translation_nn": gloss[3] or None,
                "examples": []  # Examples will be filled when iterating the examples spreadsheet
            }

        for example in examples:
            found_gloss = gloss_dict.get(example[0])
            if not found_gloss:
                warning_message(f"Did not find gloss for example: '{example[0]}'")
                continue

            gloss_example = [
                {
                    "example": example[1],
                    "language": language,
                    "transcriptions": dict()

                },
                {
                    "example": example[2],
                    "language": "nb",
                    "transcriptions": dict()
                }
            ]

            found_gloss['examples'].append(gloss_example)

        return gloss_dict


class GlossImport(Command):
    env = None
    dry_run = False

    def start(self):
        self.env = self.args.environment
        self.dry_run = self.args.dry_run

        gloss_csv_file = self.args.gloss_file
        examples_csv_file = self.args.example_file
        language = self.args.language

        gloss_dict = parse_csv_list(examples_csv_file, gloss_csv_file, language)
        import_gloss(self.env, gloss_dict, language)

    @staticmethod
    def help():
        return "Import a set of glossary concepts :^)"

    @staticmethod
    def add_args(parser):
        parser.description = GlossImport.help()
        parser.add_argument("environment", help="Environment to import gloss spreadsheets to.")
        parser.add_argument("language", help="Language relating to the import")
        parser.add_argument("gloss_file", help="CSV gloss file")
        parser.add_argument("example_file", help="CSV gloss examples file")
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not create elements in to_environment.", action="store_true"
        )
