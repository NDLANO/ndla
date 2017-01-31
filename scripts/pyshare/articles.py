import sys
import requests
import argparse
import ndla_utils

def list_embed_resources(settings, host, port):
    api_url = "http://%s:%s/intern/embedurls/%s" % (host, port, settings["subject_id"])
    embed_urls = requests.get(api_url).json()

    for key in embed_urls:
        for value in embed_urls[key]:
            print "http://ndla.no/node/%s - %s" % (key, value)

def main(main_args):
    tasks = {
        "listembeds": list_embed_resources,
    }

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: tasks.keys()}))
        return

    def parse_arguments():
        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(tasks.keys())))
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("external_subject_id", help="The external subject id")
        args = parser.parse_args(main_args[1:])

        if args.task not in tasks.keys():
            print "Unknown task. Must be one of", tasks.keys()
            sys.exit(1)

        return {"task": tasks[args.task], "env": args.environment, "subject_id": args.external_subject_id}

    settings = parse_arguments()
    function_cb = ndla_utils.run_function_in_environment(settings["env"], "article-api", "localhost", 80, settings["task"])
    function_cb(settings)
    sys.exit(0)

if __name__ == "__main__":
    main(sys.argv[1:])
