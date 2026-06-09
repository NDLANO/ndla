#!/usr/bin/python
from dataclasses import dataclass
from typing import Any, Callable, List, Optional

from dacite import Config, from_dict

from ..ApiClients import (
    ArticleApiClient,
    FrontpageInternApiClient,
    LearningpathInternApiClient,
    TaxonomyApiClient,
)
from ..s3 import S3


@dataclass
class Metadata:
    visible: bool
    customFields: dict[str, str]


@dataclass
class Node:
    id: str
    contentUri: Optional[str]
    parentId: Optional[str]
    path: Optional[str]
    url: Optional[str]
    metadata: Metadata
    topics: Optional[List["Node"]]
    resources: Optional[List["Node"]]


@dataclass
class Menu:
    articleId: int
    menu: Optional[List["Menu"]]


class Sitemap:
    base = "https://{}ndla.no"
    sitemap_header = '<?xml version="1.0" encoding="UTF-8"?>\n\
    <sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap_file_tpl = "    <sitemap><loc>{}</loc></sitemap>\n"
    sitemap_footer = "</sitemapindex>\n"

    subjects: list[Node] = []

    def __init__(self, environment: str, dry_run: bool, s3client: S3):
        url_environment = environment.replace("_", "-")
        self.s3 = s3client
        self.__taxonomy = TaxonomyApiClient(url_environment, None)
        self.__frontpage_api = FrontpageInternApiClient(url_environment)
        self.__article_api = ArticleApiClient(url_environment)
        self.__learningpath_api = LearningpathInternApiClient(url_environment)
        self.__dry_run = dry_run
        self.__metadata: dict[str, Any] = {"visible": "true", "customFields": {}}
        if environment == "prod":
            self.__base_url = self.base.format("") + "{}"
        else:
            self.__base_url = self.base.format("{}.".format(url_environment)) + "{}"

    def send_to_s3(self, filename: str, data: str) -> None:
        print("sending {} to s3".format(filename))
        self.s3.upload_as_file(filename, data)

    def delete_old_sitemaps(self) -> None:
        print("deleting old sitemaps")
        self.s3.delete_files("sitemap-urn")

    def fetch_subjects(self) -> None:
        taxonomy_subjects = self.__taxonomy.get_nodes(nodeType=["SUBJECT"]).json()
        subjects = [
            from_dict(
                data_class=Node,
                data=elem,
                config=Config(forward_references={"Node": Node}),
            )
            for elem in taxonomy_subjects
        ]
        for subject in subjects:
            metadata = subject.metadata
            if metadata.visible and (
                metadata.customFields.get("subjectCategory") == "otherResources"
                or metadata.customFields.get("subjectCategory") == "active"
            ):
                self.subjects.append(subject)

    def fetch_programmes(self) -> list[str]:
        programmes = []
        taxonomy_programmes = self.__taxonomy.get_nodes(nodeType=["PROGRAMME"]).json()
        for programme in taxonomy_programmes:
            metadata = programme.get("metadata", self.__metadata)
            if metadata.get("visible") and len(programme.get("breadcrumbs", [])) == 1:
                programmes.append(programme["url"])
        return programmes

    def fetch_about_menu(self) -> list[str]:
        article_ids: list[int] = []
        frontpage_data = self.__frontpage_api.get_frontpage_data().json()
        menu = from_dict(data_class=Menu, data=frontpage_data)

        def extract_article_ids(menu_items: List[Menu] | None) -> None:
            if menu_items is None:
                return
            for menu_item in menu_items:
                article_ids.append(menu_item.articleId)
                extract_article_ids(menu_item.menu)

        extract_article_ids(menu.menu)
        articles = self.__article_api.article_ids(
            page=1, page_size=len(article_ids), ids=",".join(map(str, article_ids))
        ).json()
        found_article_slugs = [a.get("slug") for a in articles]
        return found_article_slugs

    def build_sitemaps_index(self) -> None:
        root_url = self.__base_url.format("/")
        sitemap_data = self.sitemap_header
        if not self.__dry_run:
            self.delete_old_sitemaps()
        programme_file = self.populate_programme_file(
            root_url=self.__base_url.format("")
        )
        sitemap_data += self.sitemap_file_tpl.format(root_url + programme_file)
        about_file = self.populate_about_file(root_url=root_url)
        sitemap_data += self.sitemap_file_tpl.format(root_url + about_file)
        self.fetch_subjects()
        for subject in self.subjects:
            if subject.url is not None:
                filename = "sitemap{}.txt".format(subject.url.replace("/", "-"))
                self.populate_sitemap_file(subject, filename=filename)
                sitemap_data += self.sitemap_file_tpl.format(root_url + filename)
        sitemap_data += self.sitemap_footer
        if self.__dry_run:
            print(sitemap_data)
        else:
            self.send_to_s3("sitemap.xml", sitemap_data)

    def populate_about_file(self, root_url: str) -> str:
        slugs = self.fetch_about_menu()
        filename = "sitemap-about.txt"
        about_data = ""
        for slug in slugs:
            about_data += root_url + f"om/{slug}\n"
        if self.__dry_run:
            print(about_data)
        else:
            self.send_to_s3(filename, about_data)
        return filename

    def populate_programme_file(self, root_url: str) -> str:
        programmes = self.fetch_programmes()
        filename = "sitemap-programmes.txt"
        programme_data = ""
        programme_data += f"{root_url}/minndla\n"
        for programme in programmes:
            # TODO: New and old taxonomy urls. Simplify when all envs are updated.
            if "/utdanning" in programme:
                programme_data += root_url + f"{programme}\n"
            else:
                programme_data += root_url + f"/utdanning{programme}\n"
        if self.__dry_run:
            print(programme_data)
        else:
            self.send_to_s3(filename, programme_data)
        return filename

    def populate_sitemap_file(self, subject: Node, filename: str) -> None:
        root_url = self.__base_url.format("{}")
        sitemap_data = ""
        if subject.url is not None:
            sitemap_data = root_url.format(subject.url + "\n")
        topics = self.filter_missing_elements(
            self.__taxonomy.get_child_nodes(
                subject.id, nodeType=["TOPIC"], recursive="true"
            ).json(),
            subject.id,
        )
        topicNodes = [from_dict(data_class=Node, data=elem) for elem in topics]
        resources = self.filter_missing_elements(
            self.__taxonomy.get_child_resources(subject.id, recursive="true").json(),
            subject.id,
        )
        resourceNodes = [from_dict(data_class=Node, data=elem) for elem in resources]
        taxonomy = self.create_taxonomy_tree(subject, topicNodes, resourceNodes)
        if taxonomy.topics is not None:
            for topic in taxonomy.topics:
                sitemap_data += self.add_path_to_sitemap(root_url, topic)
        if self.__dry_run:
            print(filename)
            print(sitemap_data)
        else:
            self.send_to_s3(filename, sitemap_data)

    def filter_missing_elements(
        self, tax_elements: list[dict[Any, Any]], subject: str
    ) -> list[dict[Any, Any]]:
        def article_id(a: str) -> str:
            return a.replace("urn:article:", "").replace("undefined", "0")

        def learningpath_id(a: str) -> str:
            return a.replace("urn:learningpath:", "").replace("undefined", "0")

        subject_path = subject.replace("urn:", "")

        article_ids = []
        learningpath_ids = []
        # get all ids
        for element in tax_elements:
            urn = element.get("contentUri")
            if urn is not None:
                if urn.startswith("urn:article"):
                    article_ids.append(article_id(urn))
                else:
                    learningpath_ids.append(learningpath_id(urn))

        article_search = self.search_paginated(
            self.__article_api.search_articles, article_ids
        )
        found_article_ids = list(map(lambda a: a.get("id"), article_search))
        learningpath_search = self.search_paginated(
            self.__learningpath_api.search_learningpaths, learningpath_ids
        )
        found_learningpath_ids = list(map(lambda a: a.get("id"), learningpath_search))

        # pick correct path for current subject
        for element in tax_elements:
            paths = element.get("paths", [])
            for path in paths:
                if path.split("/")[1] == subject_path:
                    element["path"] = path
                    break

        # set path to none for missing content to avoid inclusion in sitemap
        for element in tax_elements:
            urn = element.get("contentUri")
            if urn is None:
                element["url"] = None
            else:
                if urn.startswith("urn:article"):
                    if int(article_id(urn)) not in found_article_ids:
                        element["url"] = None
                else:
                    if int(learningpath_id(urn)) not in found_learningpath_ids:
                        element["url"] = None

        return tax_elements

    def search_paginated(
        self,
        search_function: Callable[[str, int, int, str], Any],
        search_ids: list[str],
    ) -> list[Any]:
        results = []
        if len(search_ids) > 0:
            count = len(search_ids)
            iterations = count / 100
            for x in range(int(iterations) + 1):
                index = 100 * x
                ids = search_ids[index : index + 100]
                results += (
                    search_function("", 1, 100, ",".join(ids)).json().get("results", [])
                )
        return results

    def create_taxonomy_tree(
        self,
        subject: Node,
        topics: list[Node],
        resources: list[Node],
    ) -> Node:
        root_topics = [topic for topic in topics if topic.parentId == subject.id]
        for topic in root_topics:
            self.add_topics_to_topic(topic, topics, resources)
        subject.topics = root_topics
        return subject

    def add_topics_to_topic(
        self,
        parent: Node,
        topics: list[Node],
        resources: list[Node],
    ) -> None:
        child_topics = [topic for topic in topics if topic.parentId == parent.id]
        child_resources = [
            resource for resource in resources if resource.parentId == parent.id
        ]
        parent.topics = child_topics
        parent.resources = child_resources
        for topic in child_topics:
            self.add_topics_to_topic(topic, topics, resources)

    def add_path_to_sitemap(self, root_url: str, node: Node) -> str:
        sitemap_data = ""
        if node.metadata.visible and node.url is not None:
            sitemap_data += f"{root_url.format(node.url)}\n"
            if node.topics is not None:
                for topic in node.topics:
                    sitemap_data += self.add_path_to_sitemap(root_url, topic)
            if node.resources is not None:
                for resource in node.resources:
                    sitemap_data += self.add_path_to_sitemap(root_url, resource)
        return sitemap_data
