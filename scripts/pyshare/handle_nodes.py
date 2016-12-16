#!/usr/bin/python

import argparse
import json
import requests
import sys
import yaml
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
    response = requests.get("http://knowitapi.ndla.no/contents/fagresources/{}".format(subject_id), auth=(user, password))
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
    for node_id in node_ids:
        import_status = import_node(int(node_id), host, port)
        print "\"%s\": %s," % (node_id, import_status)

def import_articles(settings, host, port):
    # Retrieve a list of resources from the migration api
    resources =  get_resources_from_migration_api(settings['subject_id'])
    resources_by_type = group_resources_by_type(resources)
    num_resources = count_resources(resources_by_type)

    print json.dumps(num_resources, indent=2)
    num_nodes_to_import = sum(map(lambda type: num_resources.get(type, 0), settings['types_to_import']))
    print "Importing %d nodes to environment %s" % (num_nodes_to_import, settings['env'])

    try:
        print "{"
        # Import loop
        for node_type in settings["types_to_import"]:
            import_nodes(resources_by_type.get(node_type, []), host, port)
        print "}"
    except KeyboardInterrupt:
        pass

# flatten a list of lists
# e.g flatten_list([[1, 2], [3, 4]]) == [1, 2, 3, 4]
def flatten_list(lst):
    return [item for sublist in lst for item in sublist]

def list_embed_resources(settings, host, port):
    api_url = "http://%s:%s/intern/embedurls/%s" % (host, port, settings["subject_id"])
    embed_urls = requests.get(api_url).json()

    for key in embed_urls:
        for value in embed_urls[key]:
            print "http://ndla.no/node/%s - %s" % (key, value)

def get_article_ids(host, port):
    metadata = requests.get("http://{}:{}/articles".format(host, port)).json()
    import math
    num_pages = math.ceil(float(metadata["totalCount"]) / float(metadata["pageSize"]))

    article_ids = []
    for page_num in range(1, int(num_pages) + 1):
        metadata = requests.get("http://{}:{}/articles?page={}".format(host, port, page_num)).json()
        ids = [result["id"] for result in metadata["results"]]
        article_ids += ids

    return sorted(map(int, article_ids))

def list_images_in_articles(settings, host, port):
    article_ids = get_article_ids(host, port)

    for article_id in article_ids:
        images = requests.get("http://{}:{}/intern/imagesinarticle/{}".format(host, port, article_id)).json()
        title = requests.get("http://{}:{}/articles/{}".format(host, port, article_id)).json()["title"][0]["title"]
        if not images:
            continue

        from HTMLParser import HTMLParser
        fixUnicodeAndHtmlString = lambda target: HTMLParser().unescape(target).encode("utf-8")
        print json.dumps({
            "title": fixUnicodeAndHtmlString(title),
            "images": map(fixUnicodeAndHtmlString, images)
        }, indent=2, encoding="utf-8", ensure_ascii=False)

def main(main_args):
    tasks = {
        "import": import_articles,
        "listembeds": list_embed_resources,
        "listimages": list_images_in_articles,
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
