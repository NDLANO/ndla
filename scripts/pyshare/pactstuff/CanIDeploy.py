#!/usr/bin/env python3
import shlex
import subprocess
from subprocess import PIPE

from .PactCommand import PactCommand
from ..ndla_settings import pact_broker_url, pact_broker_username, pact_broker_password
from ..ndla_utils import get_all_local_components, milestone_message, error_message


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

    dockerfile = b"""
    FROM ruby:2.5-alpine
    RUN gem install pact_broker-client
    """
    build_proc = subprocess.Popen(shlex.split("docker build -t pactbrokerclient -"),
                                  stdout=PIPE,
                                  stderr=PIPE,
                                  stdin=PIPE)

    build_proc.communicate(input=dockerfile)
    build_proc.wait()

    ret = subprocess.call(shlex.split("docker run --rm --name pact-broker-client -it pactbrokerclient") + command)

    return ret == 0


class CanIDeploy(PactCommand):
    def start(self):
        if is_verified(self.args.tag, self.args.component, self.args.component_version):
            milestone_message("Deploying {}:{} to {} is verfied ok at pact-broker.".format(
                self.args.component,
                self.args.component_version,
                self.args.tag
            ))
        else:
            error_message("Pact broker verification was not successful, see previous output.")

    @staticmethod
    def add_args(parser):
        parser.add_argument("tag",
                            help="Tag to verify against, usually the environment you want to deploy to (Ex: test).")
        parser.add_argument("component", help="Name of component.")
        parser.add_argument("component_version", help="Version of component to test deployment.")

    @staticmethod
    def completion():
        return (
            [],  # Autocompleting tags/environment is difficult
            get_all_local_components()
        )
