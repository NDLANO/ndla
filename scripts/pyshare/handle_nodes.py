#!/usr/bin/python

import argparse
import json
from time import sleep, time

import datetime
import requests
import sys
import yaml

from ndla_utils import fail_with_message, milestone_message, autocomplete
from ndla_settings import remote_docker_config_folder
from ssh_utils import NDLASSHTunnel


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
        response = requests.post(url)
        if response.status_code == 200:
            return response.json()
    raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
        node_id, response.status_code, response.text))


def _import_articles(settings, host, port):
    # Retrieve a list of resources from the migration api
    resources = _get_resources_from_migration_api(settings['subject_id'])
    resources_by_type = _group_resources_by_type(resources)
    num_resources = _count_resources(resources_by_type)

    num_nodes_to_import = sum(map(lambda type: num_resources.get(type, 0), settings['types_to_import']))
    milestone_message("Importing %d nodes to environment %s" % (num_nodes_to_import, settings['env']))

    print json.dumps(num_resources, indent=2)
    nodes_to_import = _flatten_list([resources_by_type.get(node_type, []) for node_type in settings["types_to_import"]])
    try:
        print "{"
        # Import loop
        for node_id in nodes_to_import:
            import_status = _import_node(int(node_id), host, port)
            print "\"%s\": %s," % (node_id, import_status)
        print "}"
    except KeyboardInterrupt:
        pass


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
    teller = 1
    start = time()
    exceptions = []
    for image_id in image_ids:
        try:
            _import_image(image_id, host, port)
        except Exception as e:
            exceptions += e
        except KeyboardInterrupt:
            break

        if teller % 10 == 0:
            duration = time() - start
            tempo = teller / duration
            estimate = datetime.datetime.now() + datetime.timedelta(seconds=((len(image_ids)-teller)/tempo))
            milestone_message(
                "Have imported {} images in {} seconds. {} images per second. Estimated end time is {}".format(teller,
                                                                                                               duration,
                                                                                                               tempo,
                                                                                                               estimate))
        sleep(sleep_value)
        teller += 1
    milestone_message("Imported {} images.".format(len(image_ids)))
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
    if settings['env'] == "local":
        _import_articles(settings, 'localhost', 30002)
    else:
        with NDLASSHTunnel(settings['env'], 'article-api', 'localhost', 80) as tunnel:
            _import_articles(settings, tunnel.local_bind_address, tunnel.local_bind_port)


def main(main_args):
    tasks = {
        "import_articles": _setup_article_import,
        "import_images": _setup_image_import,
    }

    if '--complete' in main_args:
        print ' '.join(autocomplete(main_args[1:], {1: tasks.keys()}))
        return

    def parse_arguments():
        importable_types = ["fagstoff", "oppgave", "veiledning", "aktualitet", "emneartikkel"]

        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(tasks.keys())))
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("subject_id", help="The subject id to import", nargs='?')
        group = parser.add_mutually_exclusive_group()
        group.add_argument("-t", "--type",
                           help="The type of resources to import (fagstoff, oppgave, ...). Default is fagstoff")
        group.add_argument("-a", "--all", action="store_true",
                           help="Import all node types (%s)" % (", ".join(importable_types)))
        args = parser.parse_args(main_args[1:])

        if args.all:
            types_to_import = importable_types
        elif args.type:
            if args.type not in importable_types:
                print "Unknown node type %s. Valid types are '%s'" % (args.type, ", ".join(importable_types))
                sys.exit(1)
            types_to_import = [args.type]
        else:
            types_to_import = importable_types

        if args.task not in tasks.keys():
            print "Unknown task. Must be one of", tasks.keys()
            sys.exit(1)

        if args.task == 'import_articles' and args.subject_id is None:
            print "The task import_articles need the argument subject_id to be set"
            parser.print_usage()
            sys.exit(1)

        return {"task": tasks[args.task], "types_to_import": types_to_import, "env": args.environment,
                "subject_id": args.subject_id}

    settings = parse_arguments()
    settings["task"](settings)
    sys.exit(0)


if __name__ == "__main__":
    main(sys.argv[1:])
