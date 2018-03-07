# coding:utf-8

import csv
import os
import shutil
from urlparse import urlparse
import datetime

from ..ApiClients import MigrationApiClient, ArticleImportInternClient, LearningpathInternApiClient
from ..mapping import TaxonomyMapping
from ..ndla_utils import info_message, milestone_message, fail_with_message, cd, error_message
from . import ArticleImporter, LearningpathImporter, ImportErrorReportGenerator
from .ImportResult import ImportResult


class SchemaImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__file = settings["file"]
        self.__files = settings["files"]
        self.__migration_cli = MigrationApiClient()
        self.__disable_mapping = settings["disable-mapping"] or self.__env == "local"
        self.__only_map_imported = settings["only-map-imported"]
        self.__force_update_articles = settings.get("force-update-articles", False)
        milestone_message("Force update articles = {}".format(self.__force_update_articles))

    def start(self):
        with ArticleImportInternClient(self.__env, self.__force_update_articles) as article_cli, LearningpathInternApiClient(self.__env) as lp_cli:
            if self.__file:
                timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M") + "-"
                links_file_name = "{}schema-import-results.txt".format(timestamp)
                log_file_name = "{}schema-import-logs.txt".format(timestamp)
                exceptions_file_name = "{}schema-import-exceptions.txt".format(timestamp)

                statuses = [self.__import_from_csv_file(self.__file, article_cli, lp_cli, links_file_name, log_file_name, exceptions_file_name)]
            elif self.__files:
                statuses = self.__import_from_file_list(article_cli, lp_cli)
            else:
                fail_with_message("A path to a file or a directory containing imoprt schemas must be specified")
                return

        nodes_to_map = [id_ for status in statuses for id_ in status.get_imported()] if self.__only_map_imported else []

        milestone_message("Import finished")
        if not self.__disable_mapping:
            TaxonomyMapping({"env": self.__env,
                             "nodes-to-map": nodes_to_map,
                             "only-map-imported": self.__only_map_imported}).start()

        for status in statuses:
            milestone_message(status)

    def __parse_import_sheet_file(self, file):
        _, file_type = os.path.splitext(file)
        if file_type not in [".csv", ".tsv"]:
            raise Exception("Unsupported file type".format(file_type))
        dialect = "excel" if file_type.lower() == ".csv" else "excel-tab"

        with open(file) as fp:
            reader = csv.DictReader(fp, dialect=dialect)
            return [row for row in reader]

    def __get_node_ids_from_file(self, file):
        csv = self.__parse_import_sheet_file(file)

        for entry in csv:
            url_fields = ["red-adresse (url)", "Lenke til gammelt system"]
            url_field = url_fields[0] if url_fields[0] in entry else  url_fields[1]
            if url_field in entry:
                link = urlparse(entry[url_field])
                res_type = entry["Ressurstype"]
                del entry[url_field]
                del entry["Ressurstype"]

                entry["nid"] = link.path.split("/")[-1]
                entry["type"] = res_type.lower()

        def is_int(s):
            try:
                int(s)
                return True
            except:
                return False

        def entry_is_valid(e):
            return is_int(e["nid"]) and e["Import"].lower() == "x"

        valid_entries = filter(entry_is_valid, csv)
        lps = [lp for lp in valid_entries if lp["type"] == "læringssti"]
        arts = [a for a in valid_entries if a["type"] != "læringssti"]
        return {"learningpaths": lps, "articles": arts}

    def __import_from_file_list(self, article_cli, learningpath_cli):
        info_message(u"Importing articles from files {}".format(self.__files))
        files = map(os.path.abspath, self.__files) # get absolute path of the files
        import_status = []

        with cd(self.__env, verbose=True, create_if_not_exists=True):
            for file in files:
                subject_name = os.path.basename(file)
                with cd(subject_name.decode("utf-8"), verbose=True, create_if_not_exists=True):
                    timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
                    links_file = "{}-schema-import-results.txt".format(timestamp)
                    logs_file = "{}-schema-import-logs.txt".format(timestamp)
                    exceptions_file = "{}-schema-import-exceptions.txt".format(timestamp)

                    import_status += [self.__import_from_csv_file(file, article_cli, learningpath_cli, links_file, logs_file, exceptions_file)]
                    destfile = "importerte-artikler-{}.txt".format(subject_name)
                    shutil.copyfile(links_file, destfile)

                    try:
                        out_file = "ikke-importerte-artikler-{}.txt".format(subject_name)
                        ImportErrorReportGenerator({"file": exceptions_file, "output-file": out_file}).start()
                    except Exception, e:
                        error_message("Failed to generate error report: {}".format(e))

        return import_status

    def __import_from_csv_file(self, file, article_cli, learningpath_cli, links_file, logs_file, exceptions_file):
        nodes_to_import = self.__get_node_ids_from_file(file)
        articles = [] #map(lambda x: x["nid"], nodes_to_import["articles"])
        learningpaths = map(lambda x: x["nid"], nodes_to_import["learningpaths"])

        info_message("Importing {} learningpaths and {} aricles".format(len(learningpaths), len(articles)))

        subject_name = os.path.basename(file)
        article_importer = ArticleImporter({"env": self.__env})
        a_status = article_importer.import_articles_from_node_id_list(articles, article_cli, subject_name, links_file=links_file, log_file=logs_file, exceptions_file=exceptions_file)

        lp_importer = LearningpathImporter({"env": self.__env})
        l_status = lp_importer.import_learningpaths_from_nid_list(learningpaths, learningpath_cli, links_file, exceptions_file)

        tot_imported = a_status.get_imported() + l_status.get_imported()
        tot_failed = a_status.get_failed() + l_status.get_failed()

        return ImportResult(links_file, exceptions_file, subject_name, len(articles) + len(learningpaths), imported=tot_imported, failed=tot_failed)

