import sys
import requests
import argparse
import ndla_utils
from ssh_utils import NDLASSHTunnel
from Articles import ArticlesInfo

def list_embed_resources(settings, host, port):
    api_url = "http://%s:%s/intern/embedurls/%s" % (host, port, settings["subject_id"])
    embed_urls = requests.get(api_url, ).json()

    for key in embed_urls:
        for value in embed_urls[key]:
            print "http://ndla.no/node/%s - %s" % (key, value)

def setup_list_embeds(settings):
    if settings["env"] == "local":
        return list_embed_resources(settings, "localhost", 30002)
    else:
        with NDLASSHTunnel(settings["env"], "article-api", "localhost", 80) as tunnel:
            list_embed_resources(settings, tunnel.local_bind_address, tunnel.local_bind_port)

def main(main_args):
    tasks = ArticlesInfo.tasks()

    if '--complete' in main_args:
        print ' '.join(ndla_utils.autocomplete(main_args[1:], {1: tasks}))
        return

    else:
        ndla_utils.check_deploy_branch()

    def parse_arguments():
        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(tasks)))
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("-s", "--subject_id", help="A subject id to use. May or may not be used")
        parser.add_argument("-q", "--query-string", help="A beautifulsoup query string. F.ex: \"embed[data-resource='footnote']\". For documentation, see: https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors")
        args = parser.parse_args(main_args[1:])

        return {"task": args.task, "env": args.environment, "subject_id": args.subject_id, "query-string": args.query_string}

    settings = parse_arguments()
    function_to_run = ArticlesInfo(settings)
    function_to_run()
    sys.exit(0)

if __name__ == "__main__":
    main(sys.argv[1:])
