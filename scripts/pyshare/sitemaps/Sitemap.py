#!/usr/bin/python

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
        taxonomy_topics = self.__taxonomy.get_subject_topics(subject).json()
        for tax_topics in taxonomy_topics:
            if tax_topics.get("metadata", {}).get("visible"):
                if tax_topics.get("path"):
                    sitemap_data += root_url.format(tax_topics.get("path")) + "\n"
        taxonomy_resources = self.__taxonomy.get_subject_resources(subject).json()
        for tax_resource in taxonomy_resources:
            if tax_resource.get("metadata", {}).get("visible"):
                if tax_resource.get("path"):
                    sitemap_data += root_url.format(tax_resource.get("path")) + "\n"
        if self.__dry_run:
            print(sitemap_data)
        else:
            self.send_to_s3(filename, sitemap_data)
