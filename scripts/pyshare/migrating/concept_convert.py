import argparse
import csv
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict
from uuid import uuid4

from bs4 import BeautifulSoup
from dacite import from_dict

from ..command import Command
from ..ApiClients.ConceptApiClient import ConceptInternClient
from ..ApiClients.DraftApiClient import DraftApiInternClient, DraftApiClient
from ..ApiClients.TaxonomyClient import TaxonomyApiClient
from ..ndla_utils import (
    milestone_message,
    fail_with_message,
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
    license: str
    origin: Optional[str]
    creators: List[Author]
    processors: List[Author]
    rightsholders: List[Author]
    processed: bool

@dataclass
class MetaImage:
    imageId: str
    altText: str
    language: str

@dataclass
class Tag:
    tags: List[str]
    language: str

@dataclass
class Status:
    current: str
    other: List[str]

@dataclass
class VisualElement:
    visualElement: str
    language: str

@dataclass
class Responsible:
    resplonsibleId: str
    lastUpdated: str

@dataclass
class EditorNotes:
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
    id: Optional[int]
    revision: Optional[int]
    title: list[Title]
    content: list[Content]
    copyright: Optional[Copyright]
    created: str
    updated: str
    updatedBy: List[str]
    metaImage: List[MetaImage]
    tags: List[Tag]
    subjectIds: List[str]
    status: Status
    visualElement: List[VisualElement]
    responsible: Optional[Responsible]
    conceptType: str
    editorNotes: List[EditorNotes]

@dataclass
class ArticleDump:
    id: Optional[int]
    title: List[Title]
    content: List[Content]
    introduction: List[Introduction]
    copyright: Optional[Copyright]
    created: str
    updated: str
    updatedBy: str
    metaImage: List[MetaImage]
    metaDescription: List[Content]
    tags: List[Tag]
    status: Status
    published: str
    visualElement: List[VisualElement]
    responsible: Optional[Responsible]
    grepCodes: List[str]
    availability: str
    articleType: str
    priority: str
    started: bool
    disclaimer: Dict
    notes: List[str]
    requiredLibraries: List[str]
    previousVersionsNotes: List[str]
    editorLabels: List[str]
    conceptIds: List[str]
    relatedContent: List[str]
    revisionMeta: List[RevisionMeta]
    comments: List[str]

@dataclass
class NodePost:
    contentUri: Optional[str]
    language: str
    name: str
    nodeType: str
    context: bool
    visible: bool

column_headers = [
    "ForklaringsID",
    "Ansvarlig",
    "Nøkkelord",
    "Kompetansemål",
    "Emner"
]


def import_concepts(env: str, csv_file: str) -> None:
    internal_concept_api = ConceptInternClient(env)
    internal_draft_api = DraftApiInternClient(env)
    draft_api = DraftApiClient(env)
    taxonomy_api = TaxonomyApiClient(env)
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
        if concept_id is not None:
            json = internal_concept_api.get_concept_dump(int(row["ForklaringsID"])).json()
            concept = from_dict(data_class=ConceptDump, data=json)

            # Capitalize titles
            for title in concept.title:
                title.title = title.title.capitalize()

            introductions = []
            metaDescriptions = []

            for content in concept.content:
                soup = BeautifulSoup(content.content, features="html.parser")
                metaDescriptions.append(Content(content=content.content, language=content.language))
                if len(soup.get_text()) < 300:
                    introductions.append(
                        Introduction(
                            introduction=content.content,
                            language=content.language
                        )
                    )
                else:
                    if soup.body is not None:
                        firstP = str(soup.body.find('p')) or ""
                        introductions.append(
                            Introduction(
                                introduction=firstP,
                                language=content.language
                            )
                        )
                for el in concept.visualElement:
                    if el.language == content.language:
                        content.content = f"<section>{el.visualElement}<p>{content.content}</p></section>"

            # Add tags
            for tag in concept.tags:
                tag.tags = tag.tags + row["Nøkkelord"].split(";")

            new_article = ArticleDump(
                id=None,
                title=concept.title,
                introduction=introductions,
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
                notes=list(),
                previousVersionsNotes=list(),
                editorLabels=list(),
                conceptIds=list(),
                relatedContent=list(),
                revisionMeta=[RevisionMeta(id = str(uuid4()), revisionDate = concept.updated, note = "Standard revision", status = "needs-revision")],
                comments=list()
            )

            res = internal_draft_api.import_article(asdict(new_article))
            if res.status_code != 200:
                print(f"Creation failed with '{res.text}'...")

            print(res.json())

            inserted_draft = from_dict(data_class=ArticleDump, data=res.json())
            if not inserted_draft.id:
                print("Getting id failed...")
                return

            # create node
            resource = NodePost(
                contentUri= f"urn:article:{inserted_draft.id}",
                language="nb",
                name=inserted_draft.title[0].title,
                nodeType="RESOURCE",
                context=False,
                visible=True
            )
            res = taxonomy_api.create_node(asdict(resource))
            if res.status_code != 204:
                print(f"Creation failed with '{res.text}'...")
            location = res.headers.get("Location") or ""
            nodeId = location.replace("/v1/nodes/", "")

            print(f"Created node with id {nodeId}")

            # connect resource types
            taxonomy_api.connect_resource_resourcetype({
                "resourceId": nodeId,
                "resourceTypeId": "urn:resourcetype:concept",
            })
            taxonomy_api.connect_resource_resourcetype({
                "resourceId": nodeId,
                "resourceTypeId": "urn:resourcetype:conceptArticle",
            })

            # Connect to parents
            for topic in row["Emner"].split(";"):
                print(topic)
                res = taxonomy_api.create_node_connection({
                    "childId": nodeId,
                    "parentId": topic,
                })
                print(res.status_code)

            # Publish article if status is published
            if concept.status.current == "PUBLISHED":
                res = draft_api.publish_article(inserted_draft.id)


        milestone_message(f"Created article from concept {concept_id}")



class ConceptConvert(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)
        self.env: str = self.args.environment
        self.dry_run: bool = self.args.dry_run

    def start(self) -> None:
        csv_file = self.args.file

        import_concepts(self.env, csv_file)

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
