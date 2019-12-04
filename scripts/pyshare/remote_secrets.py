import sys
import argparse
from .ndla_utils import get_all_local_components, env_folders, check_deploy_branch, autocomplete, milestone_message
from .kubectl import Secrets, ConfigMaps


def _list_secrets(env, skip_secrets, skip_configmaps):
    if not skip_secrets:
        milestone_message("Secrets:")
        cli = Secrets(env)
        for secret_name in cli.list():
            print(secret_name)

    if not skip_configmaps:
        milestone_message("ConfigMaps:")
        cli = ConfigMaps(env)
        for cm_name in cli.list():
            print(cm_name)


def _get_secrets(env, regex, skip_secrets, skip_configmaps):
    if not skip_secrets:
        cli = Secrets(env)
        for x in cli.get_multiple(regex):
            print(f"{x['name']}:")
            for secret_key, secret_value in x['data'].items():
                print(f"\t{secret_key}={secret_value}")
    if not skip_configmaps:
        cli = ConfigMaps(env)
        for x in cli.get_multiple(regex):
            print(f"{x['name']}:")
            for cm_key, cm_value in x['data'].items():
                print(f"\t{cm_key}={cm_value}")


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
        parser.add_argument('--regex', '-r', help="Regex of secrets to display")
        parser.add_argument('--skip-configmap', '-s', action="store_true",
                            help="Skip configmaps (Useful for listing only secrets)")
        parser.add_argument('--skip-secrets', '-c', action="store_true",
                            help="Skip secrets (Useful for listing only configmaps)")
        parser.add_argument('--list', '-l', action="store_true", help="List all components with secrets")
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {1: environments, 2: components})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        if args.list:
            _list_secrets(args.environment, args.skip_secrets, args.skip_configmap)
        else:
            _get_secrets(args.environment, args.regex, args.skip_secrets, args.skip_configmap)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
