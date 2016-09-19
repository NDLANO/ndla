#!/usr/bin/python

import argparse
import json
import requests
import sys
import os
import yaml
from sshtunnel import SSHTunnelForwarder
import ndla_settings as settings
import ndla_utils

def get_migration_api_credentials():
    migration_yaml_file = "%s/%s/ndla/migration-api.yml" % (settings.environments_path, settings.production_environment)
    with open(migration_yaml_file, "r") as f:
        config = yaml.load(f)
        environment = {key: value for key, value in map(lambda x: x.split("="), config["migration-api"]["environment"])}
        return environment["USER"], environment["PASSWORD"]

def get_resources_from_migration_api(subject_id):
    user, password = get_migration_api_credentials()
    response = requests.post("http://knowitapi.ndla.no/contents/fagresources/{}".format(subject_id), auth=(user, password))
    return json.loads(response.text)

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
    if env == settings.local_environment:
        return None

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

def import_node(node_id, host, port):
    url = "http://%s:%s/intern/import/%d" % (host, port, node_id)
    response = requests.post(url)
    return json.loads(response.text)

def import_articles(main_args):
    parser = argparse.ArgumentParser()
    parser.add_argument("environment", help="The target environment")
    parser.add_argument("subject_id", help="The subject id to import")
    parser.add_argument("-t", "--type", default="fagstoff", help="The type of resources to import (fagstoff, oppgave, ...). Default is fagstoff")
    args = parser.parse_args(main_args)

    # Retrieve a list of resources from the migration api
    resources =  get_resources_from_migration_api(args.subject_id)
    resources_by_type = group_resources_by_type(resources)
    num_resources = count_resources(resources_by_type)

    print json.dumps(num_resources, indent=2)
    print "Importing %d %s nodes to environment %s" % (num_resources[args.type], args.type, args.environment)

    # Set up host and port to the article api
    local_host, local_port = os.environ.get("DOCKER_ADDR"), "30002"
    ssh_forwarder = setup_ssh_forwarding(args.environment)
    if ssh_forwarder:
        local_host = ssh_forwarder.local_bind_host
        local_port = ssh_forwarder.local_bind_port

    try:
        print "{"
        # Import loop
        for node_id in resources_by_type[args.type]:
            import_status = import_node(int(node_id), local_host, local_port)
            print "\"%s\": %s," % (node_id, import_status)
        print "}"

        ssh_forwarder.stop()
    except KeyboardInterrupt:
        ssh_forwarder.stop()

def main(main_args):
    tasks = {"import": import_articles}

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: tasks.keys()}))
        return

    if len(main_args) < 2 or main_args[1] not in tasks.keys():
        print "Valid options are:", tasks.keys()
        return

    tasks[main_args[1]](main_args[2:])

if __name__ == "__main__":
    main(sys.argv[1:])
