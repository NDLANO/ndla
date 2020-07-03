import sys
import argparse
from . import ndla_utils
from .Articles import ArticlesInfo

def main(main_args):
    tasks = ArticlesInfo.tasks()

    if '--complete' in main_args:
        print(' '.join(ndla_utils.autocomplete(main_args[1:], {1: tasks})))
        return

    else:
        ndla_utils.check_deploy_branch()

    def parse_arguments():
        parser = argparse.ArgumentParser(description='Import all nodes in a subject')
        parser.add_argument("task", help="The task to perform (%s)" % (" or ".join(tasks)))
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("-s", "--subject_id", help="A subject id to use. May or may not be used")
        parser.add_argument("-q", "--query-string", help="A beautifulsoup query string. F.ex: \"embed[data-resource='footnote']\". For documentation, see: https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors")
        parser.add_argument("-v", "--verbose", action="store_true", help="Be more verbose")
        parser.add_argument("-d", "--drafts", action="store_true", help="Use draft-api instead of article-api when fetching embeds")
        args = parser.parse_args(main_args[1:])

        return {
            "task": args.task,
            "env": args.environment,
            "subject_id": args.subject_id,
            "query-string": args.query_string,
            "verbose": args.verbose,
            "drafts": args.drafts
        }

    settings = parse_arguments()
    function_to_run = ArticlesInfo(settings)
    function_to_run()
    sys.exit(0)

if __name__ == "__main__":
    main(sys.argv[1:])
