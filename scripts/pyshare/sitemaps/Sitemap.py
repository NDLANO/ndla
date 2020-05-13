#!/usr/bin/python

import pprint
from ..s3 import S3
from ..ApiClients import TaxonomyApiClient


class Sitemap:
    base = 'https://{}ndla.no/'
    sitemap_header = '<?xml version="1.0" encoding="UTF-8"?>\n\
    <sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap_template = '    <sitemap><loc>{}</loc></sitemap>\n'
    sitemap_footer = '</sitemapindex>\n'

    subjects = []

    def __init__(self, environment, dry_run):
        url_environment = environment.replace("_", "-")
        self.s3 = S3("{}.sitemap.ndla".format(url_environment), environment)
        self.__taxonomy = TaxonomyApiClient(url_environment)
        self.__dry_run = dry_run
        if environment == "prod":
            self.__base_url = self.base.format("") + "{}"
        else:
            self.__base_url = self.base.format("{}.".format(url_environment)) + "{}"

    def send_to_s3(self, filename, data):
        print("sending {} to s3".format(filename))
        self.s3.upload_as_file(filename, data)

    def delete_old_sitemaps(self):
        print("deleting old sitemaps")
        self.s3.delete_files("sitemap-urn")

    def fetch_subjects(self):
        taxonomy_subjects = self.__taxonomy.get_subjects().json()
        for subject in taxonomy_subjects:
            if subject.get("metadata", {}).get("visible"):
                self.subjects.append(subject["id"])

    def build_sitemaps_index(self):
        root_url = self.__base_url.format("")
        sitemap_data = self.sitemap_header
        if not self.__dry_run:
            self.delete_old_sitemaps()
        self.fetch_subjects()
        for subject in self.subjects:
            filename = "sitemap-{}.txt".format(subject.replace(":", "-"))
            self.populate_sitemap_file(subject, filename=filename)
            sitemap_data += self.sitemap_template.format(root_url + filename)
        sitemap_data += self.sitemap_footer
        if self.__dry_run:
            print(sitemap_data)
        else:
            self.send_to_s3('sitemap.xml', sitemap_data)

    def populate_sitemap_file(self, subject, filename):
        root_url = self.__base_url.format("subjects{}")
        sitemap_data = root_url.format(subject.replace("urn:", "/") + "\n")
        topics = self.__taxonomy.get_subject_topics(subject).json()
        resources = self.__taxonomy.get_subject_resources(subject).json()
        taxonomy = self.order_taxonomy(subject, topics, resources)
        for topic in taxonomy.get("topics"):
            sitemap_data += self.add_path_to_sitemap(root_url, topic)
        if self.__dry_run:
            print(sitemap_data)
        else:
            self.send_to_s3(filename, sitemap_data)

    def order_taxonomy(self,subject, topics, resources):
        taxonomy = {}
        root_topics = [topic for topic in topics if topic.get("parent") == subject]
        for topic in root_topics:
            self.add_topics_to_topic(topic, topics, resources)
        taxonomy["topics"] = root_topics
        return taxonomy

    def add_topics_to_topic(self, parent, topics, resources):
        child_topics = [topic for topic in topics if topic.get("parent") == parent.get("id")]
        child_resources = [resource for resource in resources if resource.get("topicId") == parent.get("id")]
        parent["topics"] = child_topics
        parent["resources"] = child_resources
        for topic in child_topics:
            self.add_topics_to_topic(topic, topics, resources)

    def add_path_to_sitemap(self, root_url, tax_element):
        url = ""
        if tax_element.get("metadata", {}).get("visible"):
            if tax_element.get("path"):
                url += f"{root_url.format(tax_element.get('path'))}\n"
            if tax_element.get("topics"):
                for topic in tax_element.get("topics"):
                    url += self.add_path_to_sitemap(root_url, topic)
            if tax_element.get("resources"):
                for resource in tax_element.get("resources"):
                    url += self.add_path_to_sitemap(root_url, resource)
        return url
