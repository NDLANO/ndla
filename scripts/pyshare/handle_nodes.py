#!/usr/bin/env python

import argparse
import json
from time import sleep

import datetime
import requests
import sys
import yaml
import csv

from ndla_utils import fail_with_message, milestone_message, autocomplete, ProgressReport
from ndla_settings import remote_docker_config_folder
from ssh_utils import NDLASSHTunnel

_importable_article_types = ["fagstoff", "oppgave", "veiledning", "aktualitet", "emneartikkel"]

def _get_migration_api_credentials():
    migration_yaml_file = "{}/migration-api.yml".format(remote_docker_config_folder)
    with open(migration_yaml_file, "r") as f:
        config = yaml.load(f)
        environment = {key: value for key, value in map(lambda x: x.split("="), config["migration-api"]["environment"])}
        return environment["USER"], environment["PASSWORD"]


def _get_resources_from_migration_api(subject_id):
    user, password = _get_migration_api_credentials()
    response = requests.get("http://knowitapi.ndla.no/contents/fagresources/{}".format(subject_id),
                            auth=(user, password))
    json_response = response.json()
    if response.status_code != 200:
        fail_with_message(
            "Failed to retrieve node ids from migration api. The error was: {}".format(str(json_response)))
    return json_response


def _group_resources_by_type(resources):
    res_type = "resourceType"
    ret = {}
    for entry in resources:
        if not entry[res_type] in ret.keys():
            ret[entry[res_type]] = [entry["nodeId"]]
        else:
            ret[entry[res_type]] += [entry["nodeId"]]

    return ret


def _count_resources(resources):
    return {x: len(resources[x]) for x in resources.keys()}


# flatten a list of lists
# e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
def _flatten_list(lst):
    return [item for sublist in lst for item in sublist]


def _import_node(node_id, host, port, num_retries=1):
    url = "http://{}:{}/intern/import/{}".format(host, port, node_id)

    for i in range(0, num_retries + 1):
        response = requests.post(url, timeout=30)
        if response.status_code == 200:
            return response.json()
    raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
        node_id, response.status_code, response.text))


# read csv file and create a list of dictionaries.
def _read_csv_file(filename):
    with open(filename) as f:
        reader = csv.reader(f)
        quotes = [map(lambda x: x.decode("utf-8").strip(), row) for row in reader]
        headers = quotes.pop(0)

        def row_to_dict(row, headers):
            return {headers[i]: row[i] for i in range(0, len(headers))}

        return [row_to_dict(row, headers) for row in quotes]


def _import_articles_from_csv_file(settings, host, port):
    nodes_to_import = filter(lambda x: x["type"] in _importable_article_types, _read_csv_file(settings["file"]))
    links_file_name = "{}.import_results.txt".format(settings["file"])
    timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
    log_file_name = "{}-article-import.log".format(timestamp)
    exceptions_file_name = "{}-article-import_exceptions.log".format(timestamp)

    milestone_message("Importing {} articles to {}".format(len(nodes_to_import), settings["env"]))
    milestone_message("Writing list with links to old and new article to file {}".format(links_file_name))
    milestone_message("Writing import log to {}".format(log_file_name))
    milestone_message("Writing exceptions log to {}".format(exceptions_file_name))

    progress = ProgressReport(len(nodes_to_import))

    with open(links_file_name, "a") as links_ouput, open(log_file_name, "a") as log_ouput, open(exceptions_file_name, "a") as exceptions_output:
        for row in nodes_to_import:
            try:
                import_status = _import_node(row["nid"], host, port)
                # Look for the message in the response containing new node id; Success_messages looks like: "Successfully imported node node_id: new_id"
                success_message = [x for x in import_status["messages"] if "Successfully imported node {}:".format(row["nid"]) in x][0].split()

                node_id, new_id = success_message[-2].replace(":", ""), success_message[-1]
                if node_id != row["nid"]:
                    fail_with_message("BUG: {} does not equal".format(node_id, row["nid"]))

                print >>log_ouput, "\"%s\": %s," % (node_id, import_status)
                print >>links_ouput, "http://ndla.no/node/{} - http://ndla-frontend.{}.api.ndla.no/article/{}".format(node_id, settings["env"], new_id)
            except Exception as e:
                exceptions_output.write(json.dumps({row["nid"]: "{}".format(e)}, indent=2))
            except KeyboardInterrupt:
                break
            progress.processed_one()

def _import_articles(settings, host, port):
    # Retrieve a list of resources from the migration api
    resources = _get_resources_from_migration_api(settings['subject_id'])
    resources_by_type = _group_resources_by_type(resources)
    num_resources = _count_resources(resources_by_type)
    timestamp = datetime.datetime.now().strftime("%d%m%Y-%H%M")
    log_file_name = "{}-article-import.log".format(timestamp)
    exceptions_file_name = "{}-article-import_exceptions.log".format(timestamp)

    num_nodes_to_import = sum(map(lambda type: num_resources.get(type, 0), settings['types_to_import']))
    milestone_message("Importing %d nodes to environment %s" % (num_nodes_to_import, settings['env']))
    milestone_message("Writing import log to {}".format(log_file_name))
    milestone_message("Writing exceptions log to {}".format(exceptions_file_name))
    progress = ProgressReport(num_nodes_to_import)

    print json.dumps(num_resources, indent=2)
    nodes_to_import = _flatten_list([resources_by_type.get(node_type, []) for node_type in settings["types_to_import"]])
    with open(log_file_name, "a") as log_output, open(exceptions_file_name, "a") as exceptions_output:
        print >>log_output, "{"
        # Import loop
        for node_id in nodes_to_import:
            try:
                import_status = _import_node(int(node_id), host, port)
                print >>log_output, "\"%s\": %s," % (node_id, import_status)
            except Exception as e:
                exceptions_output.write("{}\n".format(e))
            except KeyboardInterrupt:
                break
            progress.processed_one()
        print >>log_output, "}"

def _get_all_images_from_migration_api():
    user, password = _get_migration_api_credentials()
    response = requests.get("http://knowitapi.ndla.no/images", auth=(user, password))
    json_response = response.json()
    if response.status_code != 200:
        fail_with_message(
            "Failed to retrieve images ids from migration api. The error was: {}".format(str(json_response)))
    return json_response


def _import_image(node_id, host, port, num_retries=1):
    url = "http://{}:{}/intern/import/{}".format(host, port, node_id)

    for i in range(0, num_retries + 1):
        response = requests.post(url)
        if response.status_code == 200:
            return response.json()
    raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
        node_id, response.status_code, response.text))


def _import_images(env, host, port):
    sleep_value = 0.1
    image_ids = _get_all_images_from_migration_api()
    milestone_message("Importing {} images to {}. ({}:{})".format(len(image_ids), env, host, port))
    milestone_message("Sleeping {} seconds between each import".format(sleep_value))
    progress = ProgressReport(len(image_ids))

    exceptions = []
    for image_id in image_ids:
        try:
            _import_image(image_id, host, port)
            progress.processed_one()
        except Exception as e:
            exceptions += e
        except KeyboardInterrupt:
            break

        sleep(sleep_value)

    with open('output.tmp', 'w') as outfile:
        for exception in exceptions:
            outfile.write(exception)
        milestone_message("Wrote {} exceptions to {}".format(len(exceptions), outfile.name))


def _setup_image_import(settings):
    if settings['env'] == "local":
        _import_images(settings['env'], 'localhost', 30001)
    else:
        with NDLASSHTunnel(settings['env'], 'image-api', 'localhost', 80) as tunnel:
            _import_images(settings['env'], tunnel.local_bind_address, tunnel.local_bind_port)


def _setup_article_import(settings):
    if settings["file"]:
        import_function = _import_articles_from_csv_file
    else:
        import_function = _import_articles

    if settings['env'] == "local":
        import_function(settings, 'localhost', 30002)
    else:
        with NDLASSHTunnel(settings['env'], 'article-api', 'localhost', 80) as tunnel:
            import_function(settings, tunnel.local_bind_address, tunnel.local_bind_port)

def main(main_args):
    tasks = {
        "import_articles": _setup_article_import,
        "import_images": _setup_image_import,
    }

    if '--complete' in main_args:
        print ' '.join(autocomplete(main_args[1:], {1: tasks.keys()}))
        return

    def parse_arguments():
        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(tasks.keys())))
        parser.add_argument("environment", help="The target environment")
        group = parser.add_mutually_exclusive_group()
        group.add_argument("-t", "--type",
                           help="The type of resources to import (fagstoff, oppgave, ...). Default is fagstoff")
        group.add_argument("-a", "--all", action="store_true",
                           help="Import all node types (%s)" % (", ".join(_importable_article_types)))
        subject_or_file = parser.add_mutually_exclusive_group()
        subject_or_file.add_argument("-s", "--subject_id", help="The subject id to import")
        subject_or_file.add_argument("-f", "--file", help="Import nodes where IDS are located in a CSV file")
        args = parser.parse_args(main_args[1:])

        if args.all:
            types_to_import = _importable_article_types
        elif args.type:
            if args.type not in _importable_article_types:
                print "Unknown node type %s. Valid types are '%s'" % (args.type, ", ".join(_importable_article_types))
                sys.exit(1)
            types_to_import = [args.type]
        else:
            types_to_import = _importable_article_types

        if args.task not in tasks.keys():
            print "Unknown task. Must be one of", tasks.keys()
            sys.exit(1)

        if args.task == 'import_articles' and args.subject_id is None and args.file is None:
            print "The task import_articles need the argument subject_id or file to be set"
            parser.print_usage()
            sys.exit(1)

        return {"task": tasks[args.task], "types_to_import": types_to_import, "env": args.environment,
                "subject_id": args.subject_id, "file": args.file}

    settings = parse_arguments()
    settings["task"](settings)
    sys.exit(0)


if __name__ == "__main__":
    main(sys.argv[1:])
