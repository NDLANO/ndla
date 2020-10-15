#!/usr/bin/env python
# coding:utf-8

import argparse
from ruamel import yaml
import sys
from os import path
from . import ndla_settings as settings
from .componentinfo import ComponentInfo
from .helm import Helm
from .kubectl import Kubectl, Pods
from .ndla_utils import \
    get_all_local_components, \
    get_local_bind_port, \
    env_folders, \
    autocomplete, \
    error_message, \
    milestone_message, \
    environment_state_path, \
    check_deploy_branch, \
    warning_message, \
    fail_with_message, \
    confirm, random_string, info_message
from .ApiClients.InternApiIndexClient import InternApiIndexClient


def spawn_unrelated_component(component_info):
    import pdb;
    pdb.set_trace()
    return


def get_version_from_environment(helm_cli, component_info):
    release = helm_cli.get_release(component_info.component_name)
    try:
        found_version = release[0]['app_version']
    except (IndexError, KeyError):
        found_version = None
        warning_message("Could not find release version in environment...")
        if not confirm("Continue using latest version?", default=False):
            fail_with_message("Quitting...")

    if found_version:
        milestone_message(f"Using version from environment '{found_version}' for indexing process...")
        component_info._tag = found_version
    else:
        milestone_message(f"Using version '{component_info.tag}' for indexing process...")

    return component_info


def generate_manifest(deploy_name, image, component_name, tag):
    return {
        'apiVersion': 'apps/v1',
        'kind': 'Deployment',
        'metadata': {
            'name': deploy_name,
            'labels': {
                'name': deploy_name,
                'component': component_name,
                'version': tag
            }
        },
        'spec': {
            'selector': {
                'matchLabels': {
                    'name': deploy_name
                }
            },
            'template': {
                'metadata': {
                    'labels': {
                        'name': deploy_name,
                        'component': component_name,
                        'version': tag
                    }
                },
                'spec': {
                    'containers': [
                        {
                            'name': deploy_name,
                            'image': f'{image}:{tag}',
                            'ports': [
                                {'name': 'http', 'containerPort': 80}
                            ],
                            'envFrom': [
                                {
                                    'configMapRef': {
                                        'name': 'common'
                                    }
                                },
                                {
                                    'configMapRef': {
                                        'name': f'{component_name}-search'
                                    }
                                }
                            ],
                            'readinessProbe': {
                                'httpGet': {
                                    'port': 80,
                                    'path': '/health'
                                },
                                'initialDelaySeconds': 5,
                                'successThreshold': 1,
                                'failureThreshold': 5,
                                'periodSeconds': 5,
                                'timeoutSeconds': 3
                            }
                        }
                    ]
                }
            }
        }
    }


def _index(component_info, spawn_new_instance, get_version_from_env, delete):
    milestone_message("Indexing %s in %s" % (component_info.component_name, component_info.environment))

    helm_cli = Helm(component_info.environment)
    kubecli = Kubectl(component_info.environment)
    kubernetes_manifest = None

    if get_version_from_env:
        component_info = get_version_from_environment(helm_cli, component_info)

    if spawn_new_instance:
        image = f'950645517739.dkr.ecr.eu-central-1.amazonaws.com/ndla/{component_info.component_name}'
        pod_to_forward = f'temporary-{component_info.component_name}-indexing-service-{random_string(5).lower()}'

        kubernetes_manifest = generate_manifest(
            pod_to_forward,
            image,
            component_info.component_name,
            component_info.tag
        )

        kubecli.apply(kubernetes_manifest)
    else:
        pod_to_forward = component_info.component_name

    try:
        with InternApiIndexClient(
                component_info.environment,
                pod_to_forward,
                get_local_bind_port(component_info)
        ) as client:
            pf = client.tunnel
            milestone_message(f"Forwarding {pf.pod_name}:{pf.remote_port} -> {pf.local_bind_address}:{pf.local_bind_port}...")
            info_message(f"See 'kubectl logs {pf.pod_name}' to monitor logs...")
            response = client.index(delete)
            if response.status_code != 200:
                error_message("Failed to index {}. Status code = {}, message = {}".format(
                    component_info.component_name,
                    response.status_code,
                    response.text
                ))
            else:
                milestone_message(response.text)
    finally:
        if kubernetes_manifest:
            kubecli.delete(kubernetes_manifest)


def _get_available_components():
    local_environment_dir = environment_state_path(settings.local_environment)
    with open(path.join(local_environment_dir, settings.local_docker_config_file)) as stream:
        yamlcontent = yaml.safe_load(stream)

    def component_depends_on(component_name, dependency_component):
        component_config = yamlcontent["services"][component_name]
        return "links" in component_config and dependency_component in component_config["links"]

    return [x for x in get_all_local_components() if component_depends_on(x, "search-engine")]


def main(main_args):
    components = _get_available_components()
    environments = env_folders()

    def parse_args(args):
        actions = ["build", "delete_all"]
        prog = "ndla index"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Index all resources of a component for the given environment.",
            epilog="""Example:
        $ {prog} <action> <environment> <component> Index resources of component in environment.
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('action', choices=actions, help='Build or delete indexes')
        parser.add_argument('environment', help='Environment')
        parser.add_argument('component', help='Component', nargs='+')
        parser.add_argument('--existing-container',
                            help='Will use existing container for indexing rather than start separate one. This may affect performance of the used container.',
                            action='store_true', default=False)
        parser.add_argument('--version',
                            help='Version of component to start, by default the version already running in the environment is used (Does not work with --existing-container).')
        return parser.parse_args(args)

    if '--complete' in main_args:
        print(' '.join(autocomplete(main_args[1:], {1: environments, 2: components})))
    else:
        check_deploy_branch()
        args = parse_args(main_args[1:])
        for component in args.component:
            _index(
                ComponentInfo(args.environment, component, args.version),
                spawn_new_instance=not args.existing_container,
                get_version_from_env=not bool(args.version),
                delete=args.action == "delete_all"
            )


if __name__ == '__main__':
    main(sys.argv[1:])
