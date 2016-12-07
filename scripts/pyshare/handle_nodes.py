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
    response = requests.post("http://knowitapi.ndla.no/contents/fagresources/{}".format(subject_id), auth=(user, password))
    json_response = response.json()

    if response.status_code != 200:
        print json_response
        sys.exit(1)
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

def stop_ssh_forwarding(forwarder):
    if forwarder:
        forwarder.stop()

def import_node(node_id, host, port, num_retries=1):
    url = "http://{}:{}/intern/import/{}".format(host, port, node_id)

    for i in range(0, num_retries + 1):
        response = requests.post(url)
        if response.status_code == 200:
            return response.json()
    raise Exception("Failed to import node {}: HTTP status code={}, message from server={}".format(
        node_id, response.status_code, response.text))

def import_nodes(node_ids, host, port):
    try:
        print "{"
        for node_id in node_ids:
            import_status = import_node(int(node_id), host, port)
            print "\"%s\": %s," % (node_id, import_status)
        print "}"
    except KeyboardInterrupt:
        pass

def import_articles(settings):
    # Retrieve a list of resources from the migration api
    resources =  get_resources_from_migration_api(settings['subject_id'])
    resources_by_type = group_resources_by_type(resources)
    num_resources = count_resources(resources_by_type)

    print json.dumps(num_resources, indent=2)
    num_nodes_to_import = sum(map(lambda type: num_resources[type], settings['types_to_import']))
    print "Importing %d nodes to environment %s" % (num_nodes_to_import, settings['env'])

    nodes_to_import = flatten_list([resources_by_type[type] for type in settings["types_to_import"]])
    if settings["env"] is "local":
        import_nodes(nodes_to_import, "localhost", 30002)
    else:
        with NDLASSHTunnel(settings["env"], "article-api", "0", 80) as tunnel:
            import_nodes(nodes_to_import, tunnel.local_bind_address, tunnel.local_bind_port)


# flatten a list of lists
# e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
def flatten_list(lst):
    return [item for sublist in lst for item in sublist]

def list_embed_resources(settings):
    if settings["env"] is "local":
        api_url = "http://localhost:30002/intern/embedurls/%s" % settings["subject_id"])
        embed_urls = requests.get(api_url).json()
    else:
        with NDLASSHTunnel(settings["env"], "article-api", "0", 80) as tunnel:
            host, port = tunnel.local_bind_address, tunnel.local_bind_port
            api_url = "http://%s:%d/intern/embedurls/%s" % (host, port, settings["subject_id"])
            embed_urls = requests.get(api_url).json()

    for key in embed_urls:
        for value in embed_urls[key]:
            print "http://ndla.no/node/%s - %s" % (key, value)

def main(main_args):
    tasks = {
                "import": import_articles,
                "listembeds": list_embed_resources
            }

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: tasks.keys()}))
        return

    def parse_arguments():
        importable_types = ["fagstoff", "oppgave", "veiledning", "aktualitet"]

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
    settings["task"](settings)
    sys.exit(0)

if __name__ == "__main__":
    main(sys.argv[1:])
