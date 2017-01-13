#!/usr/bin/python

import argparse
import json
import requests
import sys
import yaml

import ndla_settings
import ndla_utils
from ssh_utils import NDLASSHTunnel


def get_migration_api_credentials():
    migration_yaml_file = "%s/%s/ndla/migration-api.yml" % (ndla_settings.environments_path, ndla_settings.production_environment)
    with open(migration_yaml_file, "r") as f:
        config = yaml.load(f)
        environment = {key: value for key, value in map(lambda x: x.split("="), config["migration-api"]["environment"])}
        return environment["USER"], environment["PASSWORD"]


def get_resources_from_migration_api(subject_id):
    user, password = get_migration_api_credentials()
    response = requests.get("http://knowitapi.ndla.no/contents/fagresources/{}".format(subject_id), auth=(user, password))
    json_response = response.json()

    if response.status_code != 200:
        ndla_utils.fail_with_message("Failed to retrieve node ids from migration api. The error was: {}".format(str(json_response)))
    return json_response


def group_resources_by_type(resources):
    res_type = "resourceType"
    ret = {}
    for entry in resources:
        if not entry[res_type] in ret.keys():
            ret[entry[res_type]] = [entry["nodeId"]]
        else:
            ret[entry[res_type]] += [entry["nodeId"]]

    return ret


def count_resources(resources):
    return {x: len(resources[x]) for x in resources.keys()}

# flatten a list of lists
# e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
def flatten_list(lst):
    return [item for sublist in lst for item in sublist]

def import_node(node_id, host, port, num_retries=1):
    url = "http://{}:{}/intern/import/{}".format(host, port, node_id)

    for i in range(0, num_retries + 1):
        response = requests.post(url)
        if response.status_code == 200:
            return response.json()
    raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
        node_id, response.status_code, response.text))

def import_nodes(settings, host, port):
    # Retrieve a list of resources from the migration api
    resources = get_resources_from_migration_api(settings['subject_id'])
    resources_by_type = group_resources_by_type(resources)
    num_resources = count_resources(resources_by_type)

    num_nodes_to_import = sum(map(lambda type: num_resources.get(type, 0), settings['types_to_import']))
    ndla_utils.milestone_message("Importing %d nodes to environment %s" % (num_nodes_to_import, settings['env']))

    print json.dumps(num_resources, indent=2)
    nodes_to_import = flatten_list([resources_by_type.get(node_type, []) for node_type in settings["types_to_import"]])
    try:
        print "{"
        # Import loop
        for node_id in nodes_to_import:
            import_status = import_node(int(node_id), host, port)
            print "\"%s\": %s," % (node_id, import_status)
        print "}"
    except KeyboardInterrupt:
        pass

def main(main_args):
    tasks = {
        "import": import_nodes,
    }

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: tasks.keys()}))
        return

    def parse_arguments():
        importable_types = ["fagstoff", "oppgave", "veiledning", "aktualitet", "emneartikkel"]

        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(tasks.keys())))
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("subject_id", help="The subject id to import")
        group = parser.add_mutually_exclusive_group()
        group.add_argument("-t", "--type", help="The type of resources to import (fagstoff, oppgave, ...). Default is fagstoff")
        group.add_argument("-a", "--all", action="store_true", help="Import all node types (%s)" % (", ".join(importable_types)))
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

        return {"task": tasks[args.task], "types_to_import": types_to_import, "env": args.environment, "subject_id": args.subject_id}

    settings = parse_arguments()
    function_cb = ndla_utils.run_function_in_environment(settings["env"], "localhost", 30002, settings["task"])
    function_cb(settings)
    sys.exit(0)


if __name__ == "__main__":
    main(sys.argv[1:])
