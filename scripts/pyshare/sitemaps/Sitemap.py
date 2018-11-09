#!/usr/bin/python

from ..s3 import S3
from ..ApiClients import TaxonomyApiClient


class Sitemap:
    base = 'https://{}ndla.no/'
    sitemap_header = '<?xml version="1.0" encoding="UTF-8"?>\n\
    <sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n\
    <sitemap><loc>https://ndla.no/service/sitemap/audio.xml</loc></sitemap>\n\
    <sitemap><loc>https://ndla.no/service/sitemap/fag.xml</loc></sitemap>\n\
    <sitemap><loc>https://ndla.no/service/sitemap/fagstoff.xml</loc></sitemap>\n\
    <sitemap><loc>https://ndla.no/service/sitemap/image.xml</loc></sitemap>\n\
    <sitemap><loc>https://ndla.no/service/sitemap/lenke.xml</loc></sitemap>\n\
    <sitemap><loc>https://ndla.no/service/sitemap/oppgave.xml</loc></sitemap>\n\
    <sitemap><loc>https://ndla.no/service/sitemap/video.xml</loc></sitemap>\n'
    sitemap_template = '    <sitemap><loc>{}</loc></sitemap>\n'
    sitemap_footer = '</sitemapindex>\n'

    subjects = []

    def __init__(self, environment, dry_run):
        self.s3 = S3("{}.sitemap.ndla".format(environment), environment)
        self.__taxonomy = TaxonomyApiClient(environment)
        self.__dry_run = dry_run
        if environment == "prod":
            self.__base_url = self.base.format("") + "{}"
        else:
            self.__base_url = self.base.format("www.{}.api.".format(environment)) + "{}"

    def send_to_s3(self, filename, data):
        print("sending {} to s3".format(filename))
        self.s3.upload_as_file(filename, data)

    def fetch_subjects(self):
        taxonomy_subjects = self.__taxonomy.get_subjects().json()
        for subject in taxonomy_subjects:
            self.subjects.append(subject["id"])

    def build_sitemaps_index(self):
        root_url = self.__base_url.format("")
        sitemap_data = self.sitemap_header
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
            sitemap_data += root_url.format(tax_topics["path"]) + "\n"
        taxonomy_resources = self.__taxonomy.get_subject_resources(subject).json()
        for tax_resource in taxonomy_resources:
            sitemap_data += root_url.format(tax_resource["path"]) + "\n"
        if self.__dry_run:
            print(sitemap_data)
        else:
            self.send_to_s3(filename, sitemap_data)


if __name__ == '__main__':
    print("hallo")
