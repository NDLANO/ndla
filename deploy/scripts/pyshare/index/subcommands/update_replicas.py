import argparse
import re
from socket import socket
from typing import cast

from ...command import Command
from ...exceptions import NdlaError
from ...forward import forward_to_elasticsearch
from ...ndla_utils import (
    error_message,
    fail_with_message,
    info_message,
    milestone_message,
)
from ...ssh_utils import PortForward
from ..elasticsearch_client import Elasticsearch


class FakeEsTunnel:
    local_bind_address = "localhost"
    local_bind_port = 9200

    def close(self) -> None:
        pass


def find_free_port() -> int:
    with socket() as s:
        s.bind(("", 0))
        return cast(int, s.getsockname()[1])


class UpdateReplicas(Command):
    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Update replicas for the indexes of a given component"
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument("environment", help="Environment")
        parser.add_argument(
            "component", help="Component to update replicas settings for"
        )
        parser.add_argument(
            "num_replicas",
            help="Number of replicas to set for the indexes",
            type=int,
            nargs="?",
            default=1,
        )
        parser.add_argument(
            "--index_regex",
            "-r",
            help="Regex to match indexes to update replicas settings for, defaults to all.",
            default=".*",
        )

    @staticmethod
    def help() -> str:
        return "Update replicas for the indexes of a given component"

    def fetch_indicies(self, es_client: Elasticsearch) -> list[dict[str, str]]:
        indicies_res = es_client.list_indices()
        if indicies_res.status_code != 200:
            fail_with_message(
                f"Could not get indices... Failed with code '{indicies_res.status_code}' and body '{indicies_res.text}'"
            )
        return cast(list[dict[str, str]], indicies_res.json())

    def update_settings(
        self, num_replicas: int, index_regex: str, es_client: Elasticsearch
    ) -> None:
        setting = {"index": {"number_of_replicas": num_replicas}}

        for idx in self.fetch_indicies(es_client):
            idx_name = idx["index"]
            if index_regex and not re.match(index_regex, idx_name):
                continue

            res = es_client.put_settings(idx_name, setting)
            if res.status_code != 200:
                error_message(f"Failed to update settings for {idx_name}: {res.text}")
            else:
                milestone_message(
                    f"Updated settings for {idx_name}: {res.text} ({setting})"
                )

    def update_replicas(
        self, num_replicas: int, index_regex: str, component: str, environment: str
    ) -> None:
        info_message(
            f"Updating replicas for the indexes of {component} in {environment} environment"
        )
        try:
            if environment == "local":
                tunnel: PortForward | FakeEsTunnel | None = FakeEsTunnel()
            else:
                port = find_free_port()
                connect_str = f"{port}:{component}"
                tunnel = forward_to_elasticsearch(environment, connect_str)

            if not tunnel:
                raise NdlaError("Tunnel to elasticsearch failed")

            es_client = Elasticsearch(tunnel.local_bind_address, tunnel.local_bind_port)
            self.update_settings(num_replicas, index_regex, es_client)
        finally:
            if tunnel:
                tunnel.close()

    def start(self) -> None:
        self.update_replicas(
            num_replicas=self.args.num_replicas,
            index_regex=self.args.index_regex,
            component=self.args.component,
            environment=self.args.environment,
        )
