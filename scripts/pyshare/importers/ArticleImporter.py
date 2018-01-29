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

from .ImportResult import ImportResult

class ArticleImporter:
    importable_article_types = ["fagstoff", "oppgave", "veiledning", "aktualitet", "emneartikkel"]

    def __init__(self, settings):
        self.__env = settings["env"]
        self.__reimport_all = settings.get("reimport_all")
        self.__subject_id = settings.get("subject_id")
        self.__types_to_import = settings.get("types_to_import")
        self.__migration_cli = MigrationApiClient()
        self.__disable_mapping = settings.get("disable-mapping") or self.__env == "local"
        self.__force_overwrite_taxonomy = settings.get("force-overwrite")
        self.__node_id = settings.get("node_id")
        self.__only_map_imported = settings.get("only-map-imported")

    def start(self):
        if self.__reimport_all:
            import_function = self.__reimport_articles
        else:
            import_function = self._import_articles

        with ArticleImportInternClient(self.__env) as cli:
            import_status = import_function(cli)

        nodes_to_map = import_status.get_imported() if self.__only_map_imported else []

        info_message("Article import finished")
        if not self.__disable_mapping:
            TaxonomyMapping({"env": self.__env,
                             "force-overwrite": self.__force_overwrite_taxonomy,
                             "nodes-to-map": nodes_to_map,
                             "only-map-imported": self.__only_map_imported}).start()

        milestone_message(import_status)

    def import_articles_from_node_id_list(self, node_ids, cli, name, links_file=None, log_file=None, exceptions_file=None):
        timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
        links_file_name = links_file or "{}-article-import-results.txt".format(timestamp)
        log_file_name = log_file or "{}-article-import.log".format(timestamp)
        exceptions_file_name = exceptions_file or "{}-article-import-exceptions.log".format(timestamp)
        source_host = get_ndla_source_host(self.__env)

        info_message("Importing {} articles to {}".format(len(node_ids), self.__env))
        info_message("Writing list with links to old and new article to file {}".format(links_file_name))
        info_message("Writing import log to {}".format(log_file_name))
        info_message("Writing exceptions log to {}".format(exceptions_file_name))

        import_result = ImportResult(links_file_name, exceptions_file, name)
        progress = ProgressReport()
        with open(links_file_name, "a") as links_ouput, open(log_file_name, "a") as log_ouput, open(exceptions_file_name, "a") as exceptions_output:
            for nid in progress(node_ids):
                try:
                    import_status = cli.import_node(nid)
                    new_id = cli.get_article_id_from_import_status(nid, import_status)

                    print >>log_ouput, "\"%s\": %s," % (nid, import_status)
                    print >>links_ouput, "https://{}/node/{} - https://ndla-frontend.{}.api.ndla.no/article/{}".format(source_host, nid, self.__env, new_id)
                    import_result.update_imported(nid)
                except Exception as e:
                    exceptions_output.write(json.dumps({"http://red.ndla.no/node/{}".format(nid): "{}".format(e)}, indent=2))
                    import_result.update_failed(nid)
                except KeyboardInterrupt:
                    break

        return import_result

    def __reimport_articles(self, cli):
        with DraftApiInternClient(self.__env) as dc:
            ids = dc.get_all_imported_article_nodes()

        exteral_ids = [x["externalId"] for x in ids if "externalId" in x]
        return self.import_articles_from_node_id_list(exteral_ids, cli, "reimport")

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

    def __count_resources(self, resources):
        return {x: len(resources[x]) for x in resources.keys()}

    def _import_articles(self, cli):
        if self.__node_id is not None:
            return self.import_articles_from_node_id_list([self.__node_id], cli, "node-id")
        else:
            resources = self.__migration_cli.get_resources_for_subject(self.__subject_id)
            resources_by_type = self.__group_resources_by_type(resources)
            num_resources = self.__count_resources(resources_by_type)
            nodes_to_import = self.__flatten_list([resources_by_type.get(node_type, []) for node_type in self.__types_to_import])

            print json.dumps(num_resources, indent=2)
            return self.import_articles_from_node_id_list(nodes_to_import, cli, "subject id")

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
