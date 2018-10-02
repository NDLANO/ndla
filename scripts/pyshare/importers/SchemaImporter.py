#coding:utf-8

import csv
import os
import shutil
from urlparse import urlparse
import datetime
import logging
from uuid import uuid4

from ..ApiClients import MigrationApiClient, ArticleImportInternClient, LearningpathInternApiClient
from ..mapping import TaxonomyMapping
from ..ndla_utils import fail_with_message, cd
from ..ndla_settings import runtime_env
from ArticleImporter import ArticleImporter, ImportErrorReportGenerator
from LearningpathImporter import LearningpathImporter
from ImportResult import ImportResult
from ..s3 import S3


class SchemaImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__files = settings["files"]
        self.__migration_cli = MigrationApiClient()
        self.__disable_mapping = settings["disable-mapping"] or self.__env == "local"
        self.__only_map_imported = settings["only-map-imported"]
        self.__force_update_articles = settings.get("force-update-articles", False)
        self.__import_id = uuid4()
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        s3_result_bucket_name = os.environ.get("S3_RESULT_BUCKET_NAME", "{env}-spoling.ndla".format(env=self.__env))
        self.job_name = os.environ.get("JOB_NAME", "{}-spoling-{}".format(self.__env, timestamp))
        self.s3 = S3(s3_result_bucket_name, self.job_name)
        self.logger = self.__setup_logging()
        self.logger.info("Force update articles = {}".format(self.__force_update_articles))

    def start(self):
        if self.__files:
            statuses = self.__import_from_file_list(map(os.path.abspath, self.__files)) # get absolute path of the files
        else:
            fail_with_message("A path to a file or a directory containing import schemas must be specified")
            return

        nodes_to_map = [id_ for status in statuses for id_ in status.get_imported()] if self.__only_map_imported else []

        self.logger.info("Import finished")
        if not self.__disable_mapping:
            mapping_errors_filename = TaxonomyMapping({"env": self.__env,
                             "nodes-to-map": nodes_to_map,
                             "only-map-imported": self.__only_map_imported}).start()

            if runtime_env != "local" and runtime_env == self.__env:
                self.s3.upload_file(mapping_errors_filename, self.job_name + "/" + mapping_errors_filename, "text/plain; charset=utf-8")

        for status in statuses:
            self.logger.info("{}".format(status))

    def __parse_import_sheet_file(self, file):
        _, file_type = os.path.splitext(file)
        if file_type not in [".csv", ".tsv"]:
            raise Exception("Unsupported file type".format(file_type))
        dialect = "excel" if file_type.lower() == ".csv" else "excel-tab"

        with open(file) as fp:
            first_row_is_header = "Lenke til gammelt system" in fp.readline()
            if first_row_is_header:
                fp.seek(0)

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

    def __import_from_file_list(self, files):
        self.logger.info(u"Importing articles from files {}".format(self.__files))
        import_status = []

        with cd(self.__env, verbose=True, create_if_not_exists=True):
            for file_ in files:
                subject_name = os.path.basename(file_)
                with cd(subject_name.decode("utf-8"), verbose=True, create_if_not_exists=True):
                    timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
                    links_file = "{}-schema-import-results.txt".format(timestamp)
                    logs_file = "{}-schema-import-logs.txt".format(timestamp)
                    exceptions_file = "{}-schema-import-exceptions.txt".format(timestamp)

                    import_status += [self.__import_from_csv_file(file_, links_file, logs_file, exceptions_file)]
                    destfile = "importerte-artikler-{}.txt".format(subject_name)
                    shutil.copyfile(links_file, destfile)

                    if runtime_env != "local" and runtime_env == self.__env:
                        self.s3.upload_file(links_file, self.job_name + "/" + links_file, "text/plain; charset=utf-8")
                        self.s3.upload_file(logs_file, self.job_name + "/" + logs_file, "text/plain; charset=utf-8")
                        self.s3.upload_file(exceptions_file, self.job_name + "/" + exceptions_file, "text/plain; charset=utf-8")

                    try:
                        out_file = "ikke-importerte-artikler-{}.txt".format(subject_name)
                        ImportErrorReportGenerator({"file": exceptions_file, "output-file": out_file}).start()
                        if runtime_env != "local" and runtime_env == self.__env:
                            self.s3.upload_file(out_file, self.job_name + "/" + out_file, "text/plain; charset=utf-8")
                    except Exception, e:
                        self.logger.error("Failed to generate error report: {}".format(e))

        return import_status

    def __import_from_csv_file(self, csv_file, links_file, logs_file, exceptions_file):
        nodes_to_import = self.__get_node_ids_from_file(csv_file)
        articles = map(lambda x: x["nid"], nodes_to_import["articles"])
        learningpaths = map(lambda x: x["nid"], nodes_to_import["learningpaths"])

        article_cli = ArticleImportInternClient(self.__env, self.__force_update_articles, self.__import_id)
        learningpath_cli = LearningpathInternApiClient(self.__env)

        self.logger.info("Importing {} learningpaths and {} aricles".format(len(learningpaths), len(articles)))

        subject_name = os.path.basename(csv_file)
        article_importer = ArticleImporter({"env": self.__env})
        
        a_status = article_importer.import_articles_from_node_id_list(articles, article_cli, subject_name, links_file=links_file, log_file=logs_file, exceptions_file=exceptions_file)
        lp_importer = LearningpathImporter({"env": self.__env})
        
        l_status = lp_importer.import_learningpaths_from_nid_list(learningpaths, learningpath_cli, links_file, exceptions_file)

        tot_imported = a_status.get_imported() + l_status.get_imported()
        tot_failed = a_status.get_failed() + l_status.get_failed()

        return ImportResult(links_file, exceptions_file, subject_name, len(articles) + len(learningpaths), imported=tot_imported, failed=tot_failed)

    def __setup_logging(self):
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)

        return logger
