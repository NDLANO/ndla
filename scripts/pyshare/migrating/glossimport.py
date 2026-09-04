import argparse
import csv
from typing import Any

from ..command import Command
from ..ApiClients.ConceptApiClient import ConceptApiClient
from ..ApiClients.DraftApiClient import DraftApiClient
from ..ndla_utils import (
    warning_message,
    milestone_message,
    fail_with_message,
)

possible_glosses_headers = [
    "Oppslagsord",
    "Tradisjonell",
    "Pinyin",
    "Ordklasse",
    "Oversettelse bokmål",
    "Oversettelse nynorsk",
    "Bøyning",
    "Lenke til lydfil",
    "Lisens",
    "Opphavsperson",
]
possible_examples_headers = [
    "Oppslagsord",
    "Eksempel",
    "Pinyin",
    "Oversettelse bokmål",
    "Oversettelse nynorsk",
]

wordclass_mapping: dict[str, str] = {
    "adjektiv": "adjective",
    "adverb": "adverb",
    "determinativ": "determiner",
    "egennavn": "proper-noun",
    "hjelpeord": "auxiliary",
    "interjeksjon": "interjection",
    "komplement": "complement",
    "konjunksjon": "conjunction",
    "koverb": "coverb",
    "kvantor": "quantifier",
    "markør": "marker",
    "modalverb": "modal-verb",
    "målord": "measure-word",
    "nomen": "noun-zh",
    "nominalfrase": "noun-phrase",
    "onomatopoetikon": "onomatopoeia",
    "partikkel": "particle",
    "pekeord": "demonstrative",
    "personlig pronomen": "personal-pronoun",
    "prefiks": "suffix",  # TODO
    "preposisjon": "preposition",
    "pronomen": "pronoun",
    "spørreord": "question-word",
    "stedsord": "location-word",
    "subjunksjon": "subordinating-conjunction",
    "substantiv": "noun",
    "suffiks": "suffix",
    "tallord": "numeral",
    "tidsord": "time-word",
    "tidsuttrykk": "time-expression",
    "tilstandsverb": "stative-verb",
    "utropsord": "exclamation-word",
    "uttrykk": "expression",
    "verb": "verb",
    "verb-komplement": "verb-complement",
    "verb-objekt": "verb-object",
}


def convert_word_class(ordklasse: str) -> list[str]:
    return [
        wordclass_mapping[word_class.strip()]
        for word_class in ordklasse.split(";")
        if word_class.strip()
    ]


def import_gloss(
    env: str, gloss_dict: dict[str, dict[Any, Any]], language: str, gloss_filename: str
) -> None:
    concept_api = ConceptApiClient(env)
    draft_api = DraftApiClient(env)

    gloss_ids = []
    for gloss_name, gloss in gloss_dict.items():
        transcriptions = {}
        if (
            language == "zh"
            and gloss["transcription_pinyin"] is not None
            and len(gloss["transcription_pinyin"].strip()) > 0
        ):
            transcriptions["pinyin"] = gloss["transcription_pinyin"]
        if (
            language == "zh"
            and gloss["transcription_traditional"] is not None
            and len(gloss["transcription_traditional"].strip()) > 0
        ):
            transcriptions["traditional"] = gloss["transcription_traditional"]

        names = gloss["creators"].split(";")
        creators = []
        for name in names:
            if len(name) > 0:
                creators.append({"type": "originator", "name": name})
        license = {}
        if len(gloss["license"]) > 0:
            license = {
                "license": gloss["license"].replace(" ", "-"),
                "description": "",
                "url": "",
            }

        new_concept = {
            "language": "nb",
            "title": gloss["translation_nb"],
            "content": " ",
            "conceptType": "gloss",
            "responsibleId": "SYSTEM-TEMP",
            "copyright": {
                "license": license,
                "creators": creators,
                "rightsholders": [],
                "processors": [],
                "processed": False,
            },
            "glossData": {
                "gloss": gloss_name,
                "wordClass": gloss["wordClass"],
                "originalLanguage": gloss["originalLanguage"],
                "transcriptions": transcriptions,
                "examples": gloss["examples"],
            },
        }
        if gloss["audio"] is not None:
            audioId = list(filter(lambda x: x.isdigit(), gloss["audio"].split("/")))[-1]
            new_concept["visualElement"] = (
                f"<ndlaembed data-resource='audio' data-resource_id='{audioId}' data-type='standard'></ndlaembed>"
            )

        res = concept_api.create_concept(new_concept)
        if res.status_code != 201:
            print(f"Creation failed with '{res.text}'...")

        inserted_id = res.json().get("id")
        if not inserted_id:
            print("Getting id failed...")

        if gloss["translation_nn"] is not None:
            updated_concept = {
                "language": "nn",
                "title": gloss["translation_nn"],
                "content": " ",
                "conceptType": "gloss",
                "copyright": {
                    "license": license,
                    "creators": creators,
                    "rightsholders": [],
                    "processors": [],
                    "processed": False,
                },
                "glossData": {
                    "gloss": gloss_name,
                    "wordClass": gloss["wordClass"],
                    "originalLanguage": gloss["originalLanguage"],
                    "transcriptions": transcriptions,
                    "examples": gloss["examples"],
                },
            }
            res = concept_api.update_concept(inserted_id, updated_concept)
            if res.status_code != 200:
                print(f"Updating failed with '{res.text}'...")

        res = concept_api.update_status(inserted_id, "PUBLISHED")
        if res.status_code != 200:
            print(f"Publishing failed with '{res.text}'...")
        milestone_message(f"Imported '{gloss_name}' with id {inserted_id}")
        gloss_ids.append(inserted_id)

    # Create article with embeds
    embeds = ""
    for id in gloss_ids:
        embeds = (
            embeds
            + f"<ndlaembed data-resource='concept' data-type='block' data-content-id='{id}' data-example-langs='{language},nb'></ndlaembed>"
        )
    new_article = {
        "language": "nb",
        "title": f"imported {gloss_filename}",
        "articleType": "standard",
        "responsibleId": "SYSTEM-TEMP",
        "content": f"<section>{embeds}</section>",
    }

    res = draft_api.create_article(new_article)
    if res.status_code != 201:
        print(f"Creation failed with '{res.text}'...")

    inserted_id = res.json().get("id")
    if not inserted_id:
        print("Getting id of article failed...")

    milestone_message(f"Created article with id {inserted_id}")


def parse_csv_list(
    examples_csv_file: str, gloss_csv_file: str, language: str
) -> dict[Any, Any] | None:
    with open(gloss_csv_file) as glfile, open(examples_csv_file) as exfile:
        (glosses, examples) = csv.reader(glfile), csv.reader(exfile)

        glosses_headers = next(glosses, [])
        examples_headers = next(examples, [])

        if not all(elem in possible_glosses_headers for elem in glosses_headers):
            unknown = set(glosses_headers) - set(possible_glosses_headers)
            fail_with_message(
                f"{gloss_csv_file} did not have expected headers (unknown:{unknown}), quitting..."
            )

        if not all(elem in possible_examples_headers for elem in examples_headers):
            unknown = set(examples_headers) - set(possible_examples_headers)
            fail_with_message(
                f"{examples_csv_file} did not have expected headers (unknown:{unknown}), quitting..."
            )

        milestone_message("CSV headers ok, moving on...")

        gloss_dict: dict[Any, Any] = {}
        for gloss in glosses:
            name = gloss[0]
            if not name:
                continue

            gloss_dict[name] = {
                "gloss": name,
                "originalWordClass": gloss[glosses_headers.index("Ordklasse")],
                # "Ordklasse" may contain multiple word classes separated by ";"
                "wordClass": convert_word_class(
                    gloss[glosses_headers.index("Ordklasse")]
                ),
                "originalLanguage": language,
                "transcription_traditional": (
                    gloss[glosses_headers.index("Tradisjonell")]
                    if "Tradisjonell" in glosses_headers
                    else None
                ),
                "transcription_pinyin": (
                    gloss[glosses_headers.index("Pinyin")]
                    if "Pinyin" in glosses_headers
                    else None
                ),
                "translation_nb": (
                    gloss[glosses_headers.index("Oversettelse bokmål")]
                    if "Oversettelse bokmål" in glosses_headers
                    else None
                ),
                "translation_nn": (
                    gloss[glosses_headers.index("Oversettelse nynorsk")]
                    if "Oversettelse nynorsk" in glosses_headers
                    else None
                ),
                "audio": (
                    gloss[glosses_headers.index("Lenke til lydfil")]
                    if "Lenke til lydfil" in glosses_headers
                    else None
                ),
                "license": (
                    gloss[glosses_headers.index("Lisens")]
                    if "Lisens" in glosses_headers
                    else ""
                ),
                "creators": (
                    gloss[glosses_headers.index("Opphavsperson")]
                    if "Opphavsperson" in glosses_headers
                    else ""
                ),
                "examples": [],  # Examples will be filled when iterating the examples spreadsheet
            }

        for example in examples:
            found_gloss = gloss_dict.get(example[0])
            if not found_gloss:
                warning_message(f"Did not find gloss for example: '{example[0]}'")
                continue

            gloss_example = []
            transcriptions = {}
            if "Eksempel" in examples_headers:
                if (
                    (language == "zh")
                    and "Pinyin" in examples_headers
                    and len(example[examples_headers.index("Pinyin")].strip()) > 0
                ):
                    transcriptions["pinyin"] = example[examples_headers.index("Pinyin")]
                if (
                    (language == "zh")
                    and "Tradisjonell" in examples_headers
                    and len(example[examples_headers.index("Tradisjonell")].strip()) > 0
                ):
                    transcriptions["traditional"] = example[
                        examples_headers.index("Tradisjonell")
                    ]

                gloss_example.append(
                    {
                        "example": example[examples_headers.index("Eksempel")],
                        "language": language,
                        "transcriptions": transcriptions,
                    }
                )
            if "Oversettelse bokmål" in examples_headers:
                gloss_example.append(
                    {
                        "example": example[
                            examples_headers.index("Oversettelse bokmål")
                        ],
                        "language": "nb",
                        "transcriptions": dict(),
                    }
                )
            if "Oversettelse nynorsk" in examples_headers:
                gloss_example.append(
                    {
                        "example": example[
                            examples_headers.index("Oversettelse nynorsk")
                        ],
                        "language": "nn",
                        "transcriptions": dict(),
                    }
                )
            found_gloss["examples"].append(gloss_example)

        return gloss_dict


class GlossImport(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.env: str = self.args.environment
        self.dry_run: bool = self.args.dry_run

    def start(self) -> None:
        gloss_csv_file = self.args.gloss_file
        examples_csv_file = self.args.example_file
        language = self.args.language

        gloss_dict = parse_csv_list(examples_csv_file, gloss_csv_file, language)
        import_gloss(self.env, gloss_dict or {}, language, gloss_csv_file)

    @staticmethod
    def help() -> str:
        return "Import a set of glossary concepts :^)"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = GlossImport.help()
        parser.add_argument(
            "environment", help="Environment to import gloss spreadsheets to."
        )
        parser.add_argument("language", help="Language relating to the import")
        parser.add_argument("gloss_file", help="CSV gloss file")
        parser.add_argument("example_file", help="CSV gloss examples file")
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not create elements in to_environment.",
            action="store_true",
        )
