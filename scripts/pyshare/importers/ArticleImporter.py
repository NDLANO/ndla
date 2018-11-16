# coding:utf-8


import datetime
import io
import json
import re
import sys
from urllib.parse import urlparse
from uuid import uuid4

from ..ApiClients import MigrationApiClient, ArticleImportInternClient, DraftApiInternClient
from ..mapping import TaxonomyMapping
from ..ndla_utils import milestone_message, info_message, ProgressReport, get_ndla_source_host, print_bullet_list
from ..ndla_settings import ndla_frontend_host
from .ImportResult import ImportResult


def format_error(error_dict):
    error = []
    failed_node_ids = ", ".join(error_dict.get("failedNodeIds", []))
    nid = error_dict.get("nid", None) or failed_node_ids

    msg = "{}: {}".format(nid, error_dict.get("message", ""))
    error.append(msg)

    # Handle regular ImportException
    if "exception" in error_dict:
        ex = error_dict["exception"]
        error.append(format_error(ex))

    # Handle when ImportException.exception is ImportExceptions
    if "errors" in error_dict:
        for err in error_dict["errors"]:
            error.append(format_error(err))

    return error


class ArticleImporter:
    importable_article_types = ["fagstoff", "oppgave", "veiledning", "aktualitet", "emneartikkel"]

    def __init__(self, settings):
        self.__env = settings["env"]
        self.__reimport_all = settings.get("reimport_all")
        self.__subject_id = settings.get("subject_id")
        self.__types_to_import = settings.get("types_to_import")
        self.__migration_cli = MigrationApiClient()
        self.__disable_mapping = settings.get("disable-mapping") or self.__env == "local"
        self.__node_id = settings.get("node_id")
        self.__only_map_imported = settings.get("only-map-imported")
        self.__force_update_articles = settings.get("force-update-articles", False)
        self.__import_id = settings.get("import-id", uuid4())

    def start(self):
        if self.__reimport_all:
            import_function = self.__reimport_articles
        else:
            import_function = self._import_articles

        with ArticleImportInternClient(self.__env, self.__force_update_articles, self.__import_id) as cli:
            import_status = import_function(cli)

        nodes_to_map = import_status.get_imported() if self.__only_map_imported else []

        info_message("Article import finished")
        if not self.__disable_mapping:
            TaxonomyMapping({"env": self.__env,
                             "nodes-to-map": nodes_to_map,
                             "only-map-imported": self.__only_map_imported}).start()

        milestone_message(import_status)

    def format_successful_import(self, source_host, nid, import_status):
        new_id = import_status["articleId"]
        urls = "https://{}/node/{} - https://{}/article/{}".format(source_host, nid, ndla_frontend_host(self.__env), new_id)

        errors = import_status["errors"]
        formatted_errors = []

        for error in errors:
            formatted_errors.append(format_error(error))

        return [urls, formatted_errors]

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

        import_result = ImportResult(links_file_name, exceptions_file, name, len(node_ids))
        progress = ProgressReport()
        with open(links_file_name, "a") as links_ouput, open(log_file_name, "a") as log_ouput, open(exceptions_file_name, "a") as exceptions_output:
            for nid in progress(node_ids):
                try:
                    import_status = cli.import_node(nid)

                    print("\"%s\": %s," % (nid, import_status), file=log_ouput)

                    link = self.format_successful_import(source_host, nid, import_status)
                    print_bullet_list(link, links_ouput, bullet_string="")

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
            if not entry[res_type] in list(ret.keys()):
                ret[entry[res_type]] = [entry["nodeId"]]
            else:
                ret[entry[res_type]] += [entry["nodeId"]]

        return ret

    # flatten a list of lists
    # e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
    def __flatten_list(self, lst):
        return [item for sublist in lst for item in sublist]

    def __count_resources(self, resources):
        return {x: len(resources[x]) for x in list(resources.keys())}

    def _import_articles(self, cli):
        if self.__node_id is not None:
            return self.import_articles_from_node_id_list([self.__node_id], cli, "node-id")
        else:
            resources = self.__migration_cli.get_resources_for_subject(self.__subject_id)
            resources_by_type = self.__group_resources_by_type(resources)
            num_resources = self.__count_resources(resources_by_type)
            nodes_to_import = self.__flatten_list([resources_by_type.get(node_type, []) for node_type in self.__types_to_import])

            print(json.dumps(num_resources, indent=2))
            return self.import_articles_from_node_id_list(nodes_to_import, cli, "subject id")


class ImportErrorReportGenerator:
    def __init__(self, settings):
        self.__file = settings["file"]
        output_filename = settings.get("output-file", None)
        if output_filename:
            self.output = io.open(output_filename, "w", encoding="utf-8")
        else:
            self.output = sys.stdout

    def format_error_report(self, errors):
        formatted = []
        for ent in errors:
            if isinstance(ent, list):
                formatted += [self.format_error_report(ent)]
            elif isinstance(ent, dict) and ent.get("nids") is not None:
                formatted += ["/".join(ent["nids"]), ent["messages"]]
            else:
                formatted += [ent]
        return formatted

    def start(self):
        num_errors = 0
        for line in io.open(self.__file, "r", encoding="utf-8"):
            line = line.rstrip().strip()
            if line in ["{", "}", "}{"]:
                continue
            old_url, error_msg = line.split("\": ")
            old_url = old_url[1:]

            error_messages = self.get_error_msg(error_msg)
            formatted = self.format_error_report(error_messages)
            print_bullet_list([old_url, formatted], self.output)

            num_errors += 1

        print("Total {} errors".format(num_errors), file=sys.stderr)

    def get_error_msg(self, msg):
        dict_msg = None
        if "server={" in msg:
            js = bytes(msg[msg.index("server={") + 7:-1], "utf-8").decode("unicode_escape")
            dict_msg = json.loads(js)
        elif "Body was {" in msg:
            js = msg[msg.index("Body was {") + 9:]
            try:
                dict_msg = json.loads(js)
            except Exception:
                pass

        if not dict_msg:
            dict_msg = {"description": msg.decode("utf-8")}

        def get_error(err_msg):
            field = ""
            if isinstance(err_msg, dict):
                field = err_msg.get("field", "")
                field = field[field.find(".") + 1:]
                err_msg = err_msg["message"]

            if err_msg == None:
                return ""

            if "Body was {\"" in err_msg:
                url = err_msg[re.search("https?://", err_msg).start():]
                url = url[:url.index(". Body was")]
                url = urlparse(url)

                if "intern/import/" in url.path:
                    node_id = url.path.split("/")[-1]
                    prefix = "artikkel-import error (nid {}): ".format(node_id)
                else:
                    prefix = ""
                m = self.get_error_msg(err_msg)
                if isinstance(m, list):
                    ret = m
                else:
                    ret = prefix + m
            elif "unsupported type" in err_msg:
                s = err_msg.index("'")
                ret = "Støtter ikke importere noder av typen {}".format(err_msg[s:])
            elif "ContentBrowserConverter: Failed to import file with node id" in err_msg:
                ret = "Lenkes til fil-node bestående av flere enn 1 fil. Vi støtter å lenke til en enkeltfil, men ikke en node bestående av flere. Foreslår å bygge om artiklen til å lenke til en node med en enkelt fil"
            elif "Ooops. Something we didn't anticipate occured" in err_msg:
                ret = "Import error. Undersøkes"
            elif "contains illegal tags and/or attributes" in err_msg:
                ret = "Import error. Undersøkes"
            elif "Failed to retrieve" in err_msg and "with language" in err_msg:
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
            elif "Resource with node id(s)" in err_msg:
                ret = err_msg.replace("Resource with node id(s)", "Ressurs med node id").replace("does not exist in taxonomy", "finnes ikke i taksonomi")
            elif "Failed to import H5P with id" in err_msg and "not yet exported to new H5P service":
                ret = err_msg.replace("Failed to import H5P with id", "Kunne ikke importere artikkel: H5P med node id").replace(": Not yet exported to new H5P service", " er ikke eksportert til ny H5P tjeneste")
                ret = ret.replace("Error(s) in ContentBrowserConverter:", "")
            elif "Failed to import image with node id" in err_msg:
                ret = err_msg.replace("Failed to import image with node id", "Kunne ikke importere bilde med node id")
                ret = ret.replace("Error(s) in ContentBrowserConverter:", "")
            else:
                ret = err_msg

            return ret

        errors = []
        if "messages" in dict_msg:
            for msg in dict_msg["messages"]:
                if isinstance(msg, dict):
                    messages = msg.get("messages", []) or [msg["message"]]
                    msg["messages"] = list(map(get_error, messages))
                else:
                    msg = self.get_error_msg(msg)
                errors += [msg]
        else:
            errors = [get_error([dict_msg["description"]])]
        return errors
