#!/usr/bin/python

import argparse
import json
import requests
import sys
import os
import yaml
from sshtunnel import SSHTunnelForwarder
import ndla_settings
import ndla_utils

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

def setup_ssh_forwarding(env):
    server = SSHTunnelForwarder(
        'api-%s' % env,
        ssh_username="ndla",
        remote_bind_address=('127.0.0.1', 30002)
    )

    server.start()
    return server

def stop_ssh_forwarding(forwarder):
    if forwarder:
        forwarder.stop()

def get_host_and_port(env, ssh_forwarder=None):
    if env == ndla_settings.local_environment:
        return os.environ.get("DOCKER_ADDR"), "30002"
    else:
        if ssh_forwarder:
            return ssh_forwarder.local_bind_host, ssh_forwarder.local_bind_port
        else:
            print "SSH forwarding must be set up if importing an environment other than local"

def import_node(node_id, host, port):
    url = "http://%s:%s/intern/import/%d" % (host, port, node_id)
    response = requests.post(url)
    return json.loads(response.text)

def import_nodes(node_ids, host, port):
    for node_id in node_ids:
        import_status = import_node(int(node_id), host, port)
        print "\"%s\": %s," % (node_id, import_status)

def import_articles(main_args):
    def parse_arguments():
        importable_types = ["fagstoff", "oppgave", "veiledning", "aktualitet"]

        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("subject_id", help="The subject id to import")
        group = parser.add_mutually_exclusive_group()
        group.add_argument("-t", "--type", help="The type of resources to import (fagstoff, oppgave, ...). Default is fagstoff")
        group.add_argument("-a", "--all", action="store_true", help="Import all node types (%s)" % (", ".join(importable_types)))
        args = parser.parse_args(main_args)

        if args.all:
            types_to_import = importable_types
        elif args.type:
            if args.type not in importable_types:
                print "Unknown node type %s. Valid types are '%s'" % (args.type, ", ".join(importable_types))
                sys.exit(1)
            types_to_import = [args.type]
        else:
            types_to_import = importable_types

        return {"types_to_import": types_to_import, "env": args.environment, "subject_id": args.subject_id}

    settings = parse_arguments()

    # Retrieve a list of resources from the migration api
    resources =  get_resources_from_migration_api(settings['subject_id'])
    resources_by_type = group_resources_by_type(resources)
    num_resources = count_resources(resources_by_type)

    print json.dumps(num_resources, indent=2)
    num_nodes_to_import = sum(map(lambda type: num_resources[type], settings['types_to_import']))
    print "Importing %d nodes to environment %s" % (num_nodes_to_import, settings['env'])

    # Set up ssh forwarding if not local import
    ssh_forwarder = None
    if settings['env'] != ndla_settings.local_environment:
        ssh_forwarder = setup_ssh_forwarding(settings['env'])
        if not ssh_forwarder:
            print "Failed to set up ssh forwarding to %s" % (settings['env'])

    article_api_address, article_api_port = get_host_and_port(settings['env'], ssh_forwarder)
    try:
        print "{"
        # Import loop
        for node_type in settings["types_to_import"]:
            import_nodes(resources_by_type[node_type], article_api_address, article_api_port)
        print "}"
    except KeyboardInterrupt:
        pass

    if ssh_forwarder:
        ssh_forwarder.stop()

# flatten a list of lists
# e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
def flatten_list(lst):
    return [item for sublist in lst for item in sublist]

def list_embed_resources(main_args):
    def parse_arguments():
        parser = argparse.ArgumentParser(description='List nodes containing resources that must be embedded (the subject must be imported first)')
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("subject_id", help="The subject id to import")
        args = parser.parse_args(main_args)

        return {"env": args.environment, "subject_id": args.subject_id}

    settings = parse_arguments()

    # Set up ssh forwarding if not local import
    ssh_forwarder = None
    if settings['env'] != ndla_settings.local_environment:
        ssh_forwarder = setup_ssh_forwarding(settings['env'])
        if not ssh_forwarder:
            print "Failed to set up ssh forwarding to %s" % (settings['env'])
    article_api_address, article_api_port = get_host_and_port(settings['env'], ssh_forwarder)

    api_url = "http://%s:%s/intern/embedurls/%s" % (article_api_address, article_api_port, settings["subject_id"])
    embed_urls = requests.get(api_url).json()

    for key in embed_urls:
        for value in embed_urls[key]:
            print "http://ndla.no/node/%s - %s" % (key, value)

    if ssh_forwarder:
        ssh_forwarder.stop()

def main(main_args):
    tasks = {
                "import": import_articles,
                "listembeds": list_embed_resources
            }

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: tasks.keys()}))
        return

    if len(main_args) < 2 or main_args[1] not in tasks.keys():
        print "Valid options are:", tasks.keys()
        return

    tasks[main_args[1]](main_args[2:])

if __name__ == "__main__":
    main(sys.argv[1:])
