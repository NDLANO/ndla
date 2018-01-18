# coding:utf-8

import csv
import json
import sys
import os
from urlparse import urlparse
import csv
import shutil

import datetime

from ..ApiClients import MigrationApiClient, ArticleImportInternClient, DraftApiInternClient
from ..mapping import TaxonomyMapping
from ..ndla_utils import milestone_message, info_message, ProgressReport, get_ndla_source_host, cd


class ArticleImporter:
    importable_article_types = ["fagstoff", "oppgave", "veiledning", "aktualitet", "emneartikkel"]

    def __init__(self, settings):
        self.__env = settings["env"]
        self.__file = settings["file"]
        self.__files = settings["files"]
        self.__reimport_all = settings["reimport_all"]
        self.__subject_id = settings["subject_id"]
        self.__types_to_import = settings["types_to_import"]
        self.__migration_cli = MigrationApiClient()
        self.__disable_mapping = settings["disable-mapping"] or self.__env == "local"
        self.__force_overwrite_taxonomy = settings["force-overwrite"]
        self.__node_id = settings["node_id"]

    def start(self):
        if self.__file:
            import_function = self.__import_articles_from_csv_file
        elif self.__reimport_all:
            import_function = self.__reimport_articles
        elif self.__files:
            import_function = self.__import_articles_from_file_list
        else:
            import_function = self._import_articles

        with ArticleImportInternClient(self.__env) as cli:
            import_status = import_function(cli)

        info_message("Article import finished")
        if not self.__disable_mapping:
            TaxonomyMapping({"env": self.__env, "force-overwrite": self.__force_overwrite_taxonomy}).start()

        if import_status:
            for subject_name in import_status.keys():
                imported, not_imported = (import_status[subject_name]["num_imported"], import_status[subject_name]["num_failed"])
                if imported:
                    print "Importerte noder fra {}: {}".format(subject_name, imported)
                if not_imported:
                    print "Ikke-importerte noder fra {}: {}".format(subject_name, not_imported)

    def __import_articles_from_node_id_list(self, node_ids, cli, filename_prefix=""):
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        links_file_name = "{}{}-article-import-results.txt".format(filename_prefix, timestamp)
        log_file_name = "{}{}-article-import.log".format(filename_prefix, timestamp)
        exceptions_file_name = "{}{}-article-import-exceptions.log".format(filename_prefix, timestamp)
        source_host = get_ndla_source_host(self.__env)

        milestone_message("Importing {} articles to {}".format(len(node_ids), self.__env))
        milestone_message("Writing list with links to old and new article to file {}".format(links_file_name))
        milestone_message("Writing import log to {}".format(log_file_name))
        milestone_message("Writing exceptions log to {}".format(exceptions_file_name))

        no_imported, no_failed = 0, 0
        progress = ProgressReport()
        with open(links_file_name, "a") as links_ouput, open(log_file_name, "a") as log_ouput, open(exceptions_file_name, "a") as exceptions_output:
            for nid in progress(node_ids):
                try:
                    import_status = cli.import_node(nid)
                    new_id = cli.get_article_id_from_import_status(nid, import_status)

                    print >>log_ouput, "\"%s\": %s," % (nid, import_status)
                    print >>links_ouput, "https://{}/node/{} - https://ndla-frontend.{}.api.ndla.no/article/{}".format(source_host, nid, self.__env, new_id)
                    no_imported += 1
                except Exception as e:
                    exceptions_output.write(json.dumps({"http://red.ndla.no/node/{}".format(nid): "{}".format(e)}, indent=2))
                    no_failed += 1
                except KeyboardInterrupt:
                    break

        return {
            "result_file": links_file_name,
            "failed_file": exceptions_file_name,
            "num_imported": no_imported,
            "num_failed": no_failed
        }

    def __reimport_articles(self, cli):
        with DraftApiInternClient(self.__env) as dc:
            ids = dc.get_all_imported_article_nodes()

        exteral_ids = [x["externalId"] for x in ids if "externalId" in x]
        status = self.__import_articles_from_node_id_list(exteral_ids, cli)
        return { "reimport": status }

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
            return is_int(e["nid"]) and e["type"].decode("utf-8") != u"læringssti" and e["Import"].lower() == "x"

        return filter(entry_is_valid, csv)

    def __import_articles_from_file_list(self, cli):
        info_message(u"Importing articles from files {}".format(self.__files))
        files = map(os.path.abspath, self.__files) # get absolute path of the files
        import_status = {}

        with cd(self.__env, verbose=True, create_if_not_exists=True):
            for file in files:
                subject_name = os.path.basename(file).split("-")[0]
                if not os.path.exists(subject_name):
                    os.mkdir(subject_name)

                with cd(subject_name.decode("utf-8"), verbose=True):
                    status = self.__import_articles_from_csv_file(cli, file)[file]
                    import_status[subject_name] = status
                    destfile = "importerte-artikler-{}.txt".format(subject_name)
                    shutil.copyfile(status["result_file"], destfile)

                    out_file = "ikke-importerte-artikler-{}.txt".format(subject_name)
                    ArticleImportErrorReport({"file": status["failed_file"], "output-file": out_file}).start()

        return import_status

    def __import_articles_from_csv_file(self, cli, file=None):
        nodes_to_import = self.__get_node_ids_from_file(file or self.__file)
        return {file or self.__file: self.__import_articles_from_node_id_list(map(lambda n: n["nid"], nodes_to_import), cli)}

    def __group_resources_by_type(self, resources):
        res_type = "resourceType"
        ret = {}
        for entry in resources:
            if not entry[res_type] in ret.keys():
                ret[entry[res_type]] = [entry["nodeId"]]
            else:
                ret[entry[res_type]] += [entry["nodeId"]]

        return ret

    # flatten a list of lists
    # e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
    def __flatten_list(self, lst):
        return [item for sublist in lst for item in sublist]

    def __import_all_articles_by_subject(self, cli):
        subjects = self.__migration_cli.get_all_subjects()
        subject_count = len(subjects)
        finished_subjects = 0
        import_status = {}
        for subject in subjects:
            filename_prefix = "{}-{}-".format(subject["nid"], subject["title"].encode("utf-8"))
            resources = self.__migration_cli.get_resources_for_subject(subject["nid"])
            resources_by_type = self.__group_resources_by_type(resources)
            nodes_to_import = self.__flatten_list([resources_by_type.get(node_type, []) for node_type in self.__types_to_import])

            status = self.__import_articles_from_node_id_list(nodes_to_import, cli, filename_prefix)
            import_status[subject] = status
            finished_subjects += 1
            milestone_message("------- Finished with {}/{} subjects -------".format(finished_subjects, subject_count))
        return import_status

    def __count_resources(self, resources):
        return {x: len(resources[x]) for x in resources.keys()}

    def _import_articles(self, cli):
        if self.__subject_id == "all":
            return self.__import_all_articles_by_subject(cli)
        elif self.__node_id is not None:
            return { self.__node_id: self.__import_articles_from_node_id_list([self.__node_id], cli) }
        else:
            resources = self.__migration_cli.get_resources_for_subject(self.__subject_id)
            resources_by_type = self.__group_resources_by_type(resources)
            num_resources = self.__count_resources(resources_by_type)
            nodes_to_import = self.__flatten_list([resources_by_type.get(node_type, []) for node_type in self.__types_to_import])

            print json.dumps(num_resources, indent=2)
            return { self.__subject_id: self.__import_articles_from_node_id_list(nodes_to_import, cli) }


class ArticleImportErrorReport:
    def __init__(self, settings):
        self.__file = settings["file"]
        output_filename = settings.get("output-file", None)
        if output_filename:
            self.output = open(output_filename, "w")
        else:
            self.output = sys.stdout

    def start(self):
        for line in open(self.__file, "r"):
            line = line.rstrip().strip()
            if line in ["{", "}", "}{"]:
                continue
            old_url, error_msg = line.split("\": ")
            old_url = old_url[1:]
            out = u"{} - {}".format(old_url, self.get_error_msg(error_msg))
            print >>self.output, out.encode("utf-8")

    def get_error_msg(self, msg):
        dict_msg = None
        if "server={" in msg:
            js = msg[msg.index("server={") + 7:-1].decode("string-escape")
            dict_msg = json.loads(js)

        if not dict_msg:
            return msg.decode("utf-8")

        def get_error(err_msg):
            field = ""
            if isinstance(err_msg, dict):
                field = err_msg.get("field", "")
                field = field[field.index(".") + 1:]
                err_msg = err_msg["message"]

            if "unsupported type" in err_msg:
                s = err_msg.index("'")
                ret = "Støtter ikke importere noder av typen {}".format(err_msg[s:].encode("utf-8"))
            elif "ContentBrowserConverter: Failed to import file with node id" in err_msg:
                ret = "Lenkes til fil-node bestående av flere enn 1 fil. Vi støtter å lenke til en enkeltfil, men ikke en node bestående av flere. Foreslår å bygge om artiklen til å lenke til en node med en enkelt fil"
            elif "Ooops. Something we didn't anticipate occured" in err_msg:
                ret = "Import error. Undersøkes"
            elif "contains illegal tags and/or attributes" in err_msg:
                ret = "Import error. Undersøkes"
            elif "Failed to retrieve" in err_msg and u"with language" in err_msg:
                ret = "Feilet pga. node referert til via contentbrowser ikke kunne importeres med samme språk {}".format(err_msg[err_msg.rfind("("):])
            elif "Error importing node(s)" in err_msg:
                ret = "Kunne ikke importere noder med ider {}. Undersøkes".format(err_msg[err_msg.rfind(" ") + 1:])
            elif "Required field is empty" in err_msg:
                ret = "Noden har ikke innhold"
            elif "contains illegal html-characters" in err_msg:
                ret = "{} inneholder ulovlige html tags. Undersøkes. ".format(field)
            elif "Unsupported content" in err_msg:
                ws = err_msg.split(" ")
                typ, id = ws[-6], ws[-1]
                ret = "Innhold av type {} ({}) er ikke støttet".format(typ, id)
            else:
                ret = err_msg

            return ret.decode("utf-8")

        # print dict_msg
        if "messages" not in dict_msg.keys():
            return get_error(dict_msg["description"])
        return ", ".join(map(get_error, dict_msg["messages"]))
