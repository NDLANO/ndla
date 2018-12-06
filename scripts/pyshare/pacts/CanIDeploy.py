#!/usr/bin/env python3
import shlex
import subprocess
import requests
from requests.auth import HTTPBasicAuth
import docker
from subprocess import PIPE
from io import BytesIO

from .PactCommand import PactCommand
from ..ndla_settings import pact_broker_url, pact_broker_username, pact_broker_password
from ..ndla_utils import get_all_local_components, milestone_message, error_message, fail_with_message
from ..componentinfo import ComponentInfo


def is_verified(tag, pacticipant, version):
    command = [
        "pact-broker",
        "can-i-deploy",
        "--broker-base-url", pact_broker_url,
        "--broker-username", pact_broker_username,
        "--broker-password", pact_broker_password,
        "--pacticipant", pacticipant,
        "--version", version,
        "--to", tag
    ]

    dockerfile = BytesIO(
        b"""
        FROM ruby:2.5-alpine
        RUN gem install pact_broker-client
        """
    )
    docker_client = docker.from_env()
    docker_tag = "pactbrokerclient"

    image, _ = docker_client.images.build(fileobj=dockerfile, tag=docker_tag)

    container = docker_client.containers.run(docker_tag,
                                             command="sleep 10",
                                             name="pact-broker-client",
                                             network="local_ndla-network",
                                             detach=True,
                                             auto_remove=True)

    exit_code, output = container.exec_run(command)
    container.remove(force=True)

    print(str(output, 'utf-8'))
    return exit_code == 0


def is_pacticipant(name):
    res = requests.get("{}/pacticipants".format(pact_broker_url),
                       auth=HTTPBasicAuth(pact_broker_username, pact_broker_password))

    if res.status_code != 200:
        raise Exception(
            "Could not fetch pacticipants, got status code: {}, and body '{}'".format(res.status_code, res.text))

    return name in list(map(lambda x: x['name'], res.json().get("pacticipants")))


class CanIDeploy(PactCommand):

    def start(self):
        component_info = ComponentInfo(self.args.tag, self.args.component, self.args.component_version)

        if component_info.is_latest_tag():
            try:
                rev = component_info.get_latest_release_key().split('.')[0].split('/')[-1]
                if not rev:
                    fail_with_message(
                        "Failed to fetch information about component '%s'" % component_info.component_name)
            except IndexError:
                rev = component_info._tag
        else:
            rev = component_info._tag

        if is_verified(self.args.tag, self.args.component, rev):
            milestone_message("Deploying {}:{} to {} is verified ok at pact-broker.".format(
                self.args.component,
                self.args.component_version,
                self.args.tag
            ))
            return 0
        else:
            error_message("Pact broker verification was not successful, see previous output.")
            return 1

    @staticmethod
    def add_args(parser):
        parser.add_argument("tag",
                            help="Tag to verify against, usually the environment you want to deploy to (Ex: test).")
        parser.add_argument("component", help="Name of component.")
        parser.add_argument("component_version", help="Version of component to test deployment.")

    @staticmethod
    def completion():
        return (
            [],  # Auto-completing tags/environment is difficult
            get_all_local_components(),
            ["latest"]
        )
