import sys
import argparse
import json
from .ndla_utils import get_all_local_components, env_folders, check_deploy_branch, autocomplete
from .s3 import S3

def _list_secrets(env):
    bucket = "%s.secrets.ndla" % env
    for object in S3(bucket, env).list_objects():
        print(object["Key"])

def _get_secrets(env, component):
    bucket = "%s.secrets.ndla" % env
    obj = S3(bucket, env).download_as_json("{}.secrets".format(component))
    print(json.dumps(obj, indent=2))

def main(main_args):
    components = get_all_local_components()
    environments = env_folders()

    def parse_args(args):
        prog = "ndla secrets"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Get secrets for a component",
            epilog="""Example:
        $ {prog} <environment> <component> # Get secrets for a component in an environment
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('environment', help="Environment for the component")
        parser.add_argument('-c", "--component', action="store", dest="component", help="Component to list secrests for")
        parser.add_argument('-l', '--list', action="store_true", help="List all components with secrets")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {1: environments, 2: components})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        if args.list:
            _list_secrets(args.environment)
        else:
            _get_secrets(args.environment, args.component)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
