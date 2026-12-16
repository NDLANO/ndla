import argparse
import csv
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from typing import Any
from uuid import uuid4

from bs4 import BeautifulSoup
from dacite import Config, exceptions, from_dict

from ..ApiClients.ConceptApiClient import ConceptInternClient
from ..ApiClients.DraftApiClient import DraftApiClient, DraftApiInternClient
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..command import Command
from ..ndla_utils import (
    fail_with_message,
    milestone_message,
)


@dataclass
class Author:
    type: str
    name: str


@dataclass
class Title:
    title: str
    language: str


@dataclass
class Introduction:
    introduction: str
    language: str


@dataclass
class Content:
    content: str
    language: str


@dataclass
class Copyright:
    license: str | None
    origin: str | None
    creators: list[Author]
    processors: list[Author]
    rightsholders: list[Author]
    processed: bool


@dataclass
class MetaImage:
    imageId: str
    altText: str
    language: str


@dataclass
class Tag:
    tags: list[str]
    language: str


@dataclass
class Status:
    current: str
    other: list[str]


@dataclass
class VisualElement:
    visualElement: str
    language: str


@dataclass
class Responsible:
    responsibleId: str
    lastUpdated: str


@dataclass
class EditorNote:
    note: str
    user: str
    status: Status
    timestamp: str


@dataclass
class RevisionMeta:
    id: str
    revisionDate: str
    note: str
    status: str


@dataclass
class ConceptDump:
    id: int | None
    revision: int | None
    title: list[Title]
    content: list[Content]
    copyright: Copyright | None
    created: str
    updated: str
    updatedBy: list[str]
    metaImage: list[MetaImage]
    tags: list[Tag]
    subjectIds: list[str]
    status: Status
    visualElement: list[VisualElement]
    responsible: Responsible | None
    conceptType: str
    editorNotes: list[EditorNote]


@dataclass
class ArticleDump:
    id: int | None
    title: list[Title]
    content: list[Content]
    introduction: list[Introduction]
    copyright: Copyright | None
    created: str
    updated: str
    updatedBy: str
    metaImage: list[MetaImage]
    metaDescription: list[Content]
    tags: list[Tag]
    status: Status
    published: str
    visualElement: list[VisualElement]
    responsible: Responsible | None
    grepCodes: list[str]
    availability: str
    articleType: str
    priority: str
    started: bool
    disclaimer: Any
    notes: list[EditorNote]
    requiredLibraries: list[str]
    previousVersionsNotes: list[str]
    editorLabels: list[str]
    conceptIds: list[str]
    relatedContent: list[str]
    revisionMeta: list[RevisionMeta]
    comments: list[str]


@dataclass
class Draft:
    id: int
    title: Title
    status: Status


@dataclass
class NodePost:
    contentUri: str | None
    language: str
    name: str
    nodeType: str
    context: bool
    visible: bool


@dataclass
class Node:
    id: str
    name: str


column_headers = [
    "Forklaringsartikkel",
    "ForklaringsID",
    "Ansvarlig",
    "Nøkkelord",
    "Kompetansemål",
    "Emner",
]


class ConceptConvert(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.env: str = self.args.environment
        self.dry_run: bool = self.args.dry_run
        self.internal_concept_api = ConceptInternClient(self.env)
        self.internal_draft_api = DraftApiInternClient(self.env)
        self.draft_api = DraftApiClient(self.env)
        self.taxonomy_api = TaxonomyApiClient(self.env)
        self.subjectDict: dict[str, Any] = {}

    def start(self) -> None:
        csv_file = self.args.file

        self.import_concepts(self.env, csv_file)

    def import_concepts(self, env: str, csv_file: str) -> None:
        list_of_dicts = []
        with open(csv_file) as file:
            concepts = csv.DictReader(file)
            for row in concepts:
                list_of_dicts.append(row)

        for row in list_of_dicts:
            if not all(key in row for key in column_headers):
                fail_with_message("The CSV file does not contain the expected headers.")
                return

            concept_id = row["ForklaringsID"]
            name = ""
            draftId = None
            status = ""
            if concept_id is not None and concept_id != "" and concept_id != "#N/A":
                json = self.internal_concept_api.get_concept_dump(
                    int(concept_id)
                ).json()
                try:
                    concept = from_dict(data_class=ConceptDump, data=json)
                    status = concept.status.current
                    concept_draft = self.create_draft_from_concept(concept, row)
                    draftId = concept_draft.id
                    name = concept_draft.title[0].title
                except exceptions.MissingValueError as error:
                    fail_with_message(
                        f"Failed to create draft from concept. {concept_id} {error}"
                    )
            else:
                new_draft = self.create_draft_from_row(row)
                draftId = new_draft.id
                status = new_draft.status.current
                name = new_draft.title.title

            if draftId is None:
                fail_with_message("Failed to create draft from concept.")
                return

            # create node
            resource = NodePost(
                contentUri=f"urn:article:{draftId}",
                language="nb",
                name=str(name),
                nodeType="RESOURCE",
                context=False,
                visible=True,
            )
            res = self.taxonomy_api.create_node(asdict(resource))

            location = res.headers.get("Location") or ""
            nodeId = location.replace("/v1/nodes/", "")

            # connect resource types
            self.taxonomy_api.connect_resource_resourcetype(
                {
                    "resourceId": nodeId,
                    "resourceTypeId": "urn:resourcetype:concept",
                }
            )
            self.taxonomy_api.connect_resource_resourcetype(
                {
                    "resourceId": nodeId,
                    "resourceTypeId": "urn:resourcetype:conceptArticle",
                }
            )

            # Connect to parents
            for topic in row["Emner"].split(";"):
                res = self.taxonomy_api.create_node_connection(
                    {
                        "childId": nodeId,
                        "parentId": topic,
                    }
                )

            # Publish article if concept status is published
            if status == "PUBLISHED":
                res = self.draft_api.publish_article(draftId)

            milestone_message("Created article from concept")

    def create_draft_from_row(self, row: dict[str, str]) -> Draft:
        # return new article
        inFiveYears = datetime.now() + timedelta(days=365 * 5)
        new_article = {
            "language": "nb",
            "title": row["Forklaringsartikkel"],
            "introduction": row["Forklaringsartikkel"],
            "content": row["Forklaringsartikkel"],
            "metaDescription": row["Forklaringsartikkel"],
            "tags": row["Nøkkelord"].split(";"),
            "grepCodes": row["Kompetansemål"].split(";"),
            "articleType": "standard",
            "priority": "unspecified",
            "availability": "everyone",
            "responsibleId": "TQ4PTLdcsPWRhfNxGVfRAlt9",
            "revisionMeta": [
                {
                    "new": "true",
                    "revisionDate": inFiveYears.isoformat(timespec="seconds"),
                    "note": "Automatisk revisjonsdato satt av systemet.",
                    "status": "needs-revision",
                }
            ],
            "copyright": {
                "creators": [{"type": "writer", "name": "Haldor Hove"}],
                "processors": [],
                "rightsholders": [],
                "processed": False,
            },
        }
        res = self.draft_api.create_article(new_article)
        return from_dict(data_class=Draft, data=res.json(), config=Config(strict=False))

    def create_draft_from_concept(
        self, concept: ConceptDump, row: dict[str, str]
    ) -> ArticleDump:
        # Capitalize titles
        for title in concept.title:
            title.title = title.title[0].upper() + title.title[1:]

        metaDescriptions = []

        for content in concept.content:
            # make sure we have some kind of paragraphs
            if "\n" in content.content:
                parts = content.content.split("\n")
                parts = [part for part in parts if len(part) > 0]
                content.content = "".join(f"<p>{part.strip()} </p>" for part in parts)
            if "<p>" not in content.content:
                content.content = f"<p>{content.content}</p>"

            soup = BeautifulSoup(content.content, features="html.parser")
            if len(soup.get_text()) <= 155:
                metaDescriptions.append(
                    Content(content=soup.get_text(), language=content.language)
                )
            else:
                metaDescriptions.append(
                    Content(
                        content=soup.get_text()[0:152] + "...",
                        language=content.language,
                    )
                )

            for el in concept.visualElement:
                if el.language == content.language:
                    content.content = (
                        f"<section>{el.visualElement}<p>{content.content}</p></section>"
                    )

        # Fetch subjects
        if len(concept.subjectIds) > 0:
            for id in concept.subjectIds:
                if id not in self.subjectDict:
                    json = self.taxonomy_api.get_node(id).json()
                    if json is not None:
                        self.subjectDict[id] = from_dict(data_class=Node, data=json)

        # Add tags
        for tag in concept.tags:
            tag.tags = tag.tags + row["Nøkkelord"].split(":")
            # split old list of tags
            splitted: list[str] = []
            for tags in tag.tags:
                if ":" in tags:
                    splitted = splitted + tags.split(":")
                else:
                    splitted = splitted + [tags]

            tag.tags = list(set(splitted))
            # remove empty tags
            tag.tags = [tags for tags in tag.tags if tags != "" and tags != "\n"]
            # Add subjects as tag
            for id in concept.subjectIds:
                tag.tags = tag.tags + [self.subjectDict[id].name]

        inFiveYears = datetime.now() + timedelta(days=365 * 5)
        new_article = ArticleDump(
            id=None,
            title=concept.title,
            introduction=[],
            content=concept.content,
            copyright=concept.copyright,
            created=concept.created,
            updated=concept.updated,
            updatedBy=concept.updatedBy[0],
            metaImage=concept.metaImage,
            metaDescription=metaDescriptions,
            tags=concept.tags,
            status=Status(current="IN_PROGRESS", other=list()),
            published=concept.updated,
            visualElement=[],
            responsible=concept.responsible,
            grepCodes=row["Kompetansemål"].split(";"),
            articleType="standard",
            priority="unspecified",
            availability="everyone",
            started=False,
            disclaimer={},
            requiredLibraries=list(),
            notes=[
                EditorNote(
                    note=f"Importert fra forklaring {concept.id}",
                    user="System",
                    status=Status(current="IN_PROGRESS", other=list()),
                    timestamp=datetime.now().isoformat(timespec="seconds"),
                )
            ],
            previousVersionsNotes=list(),
            editorLabels=list(),
            conceptIds=list(),
            relatedContent=list(),
            revisionMeta=[
                RevisionMeta(
                    id=str(uuid4()),
                    revisionDate=inFiveYears.isoformat(timespec="seconds"),
                    note="Automatisk revisjonsdato satt av systemet.",
                    status="needs-revision",
                )
            ],
            comments=list(),
        )

        res = self.internal_draft_api.import_article(asdict(new_article))
        inserted_draft = from_dict(data_class=ArticleDump, data=res.json())
        return inserted_draft

    @staticmethod
    def help() -> str:
        return "Import a set of glossary concepts :^)"

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = ConceptConvert.help()
        parser.add_argument(
            "environment", help="Environment to import gloss spreadsheets to."
        )
        parser.add_argument("file", help="CSV concept file")
        parser.add_argument(
            "--dry-run",
            "-d",
            help="Dry run. Do not create elements in to_environment.",
            action="store_true",
        )
