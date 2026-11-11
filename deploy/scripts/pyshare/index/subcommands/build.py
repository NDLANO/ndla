import argparse

from ... import standalone_job
from ...command import Command
from ...componentinfo import ComponentInfo
from ...ndla_utils import env_folders, fail_with_message, milestone_message

STANDALONE_JOB = "index"
# TODO: Remove when APIs supporting `STANDALONE_JOB` are deployed to all environments
LEGACY_ENABLED_ENV_KEYS = {"search-api": "STANDALONE_INDEXING_ENABLED"}


def _index_env(component: str, search_server: str | None) -> dict[str, str]:
    env = {"SEARCH_SERVER": search_server} if search_server else {}
    if legacy_key := LEGACY_ENABLED_ENV_KEYS.get(component):
        env[legacy_key] = "true"
    return env


def _index_resources(component_info: ComponentInfo) -> standalone_job.Resources:
    if component_info.is_local_env():
        return {}
    if component_info.component_name == "search-api":
        return {
            "limits": {"cpu": "3", "memory": "13Gi"},
            "requests": {"memory": "13Gi"},
        }
    return {"limits": {"cpu": "3"}}


class BuildIndex(Command):
    def start(self) -> None:
        failed = []
        for component in self.args.component:
            component_info = ComponentInfo(
                self.args.environment, component, self.args.version
            )
            milestone_message(
                f"Indexing {component} in '{component_info.environment}' environment..."
            )
            succeeded = standalone_job.run_job(
                component_info,
                STANDALONE_JOB,
                env=_index_env(component, self.args.search_server),
                resources=_index_resources(component_info),
                follow=not self.args.no_follow,
            )
            if not succeeded:
                failed.append(component)

        if failed:
            fail_with_message(f"Indexing failed for {', '.join(failed)}.")

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = BuildIndex.help()
        parser.epilog = """Example:
        $ {prog} test article-api draft-api # Index article-api and draft-api in test.
        """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        env_arg = parser.add_argument("environment", help="Environment")
        env_arg.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]
        parser.add_argument("component", help="Component", nargs="+")
        parser.add_argument(
            "--version",
            help="Version of component to run, defaults to the version deployed in the environment.",
        )
        parser.add_argument(
            "--search-server",
            help="Override search-server url. Useful for doing blue-green deployments of search-components (Must be reachable from within cluster).",
        )
        parser.add_argument(
            "--no-follow",
            action="store_true",
            default=False,
            help="Create the jobs and exit instead of streaming their logs.",
        )

    @staticmethod
    def help() -> str:
        return "Index all resources of a component in a standalone job for the given environment."
