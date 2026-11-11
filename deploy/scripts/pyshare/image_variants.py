import argparse

from . import standalone_job
from .command import Command
from .componentinfo import ComponentInfo
from .ndla_utils import env_folders, fail_with_message, info_message

COMPONENT_NAME = "image-api"
STANDALONE_JOB = "variant-generation"
MODE_ENV_KEY = "STANDALONE_VARIANT_GENERATION_MODE"
# TODO: Remove when image-api supporting `STANDALONE_JOB` is deployed to all environments
LEGACY_ENABLED_ENV_KEY = "STANDALONE_VARIANT_GENERATION_ENABLED"
AVAILABLE_MODES = ["MissingOnly", "ReplaceAll"]
JOB_TTL_SECONDS = 365 * 24 * 60 * 60


def _normalize_mode(value: str) -> str:
    """Accept any casing on the command line, but pass the exact enum name to image-api."""
    for mode in AVAILABLE_MODES:
        if mode.lower() == value.lower():
            return mode
    return value


class ImageVariants(Command):
    def start(self) -> None:
        mode = self.args.mode
        component_info = ComponentInfo(
            self.args.environment, COMPONENT_NAME, self.args.version
        )

        info_message(f"Generating image variants in '{mode}' mode.")
        succeeded = standalone_job.run_job(
            component_info,
            STANDALONE_JOB,
            job_name=self.args.name,
            env={MODE_ENV_KEY: mode, LEGACY_ENABLED_ENV_KEY: "true"},
            ttl_seconds_after_finished=JOB_TTL_SECONDS,
            follow=not self.args.no_follow,
        )
        if not succeeded:
            fail_with_message("Image variant generation failed.")

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = ImageVariants.help()
        parser.epilog = """Examples:
        $ {prog} test MissingOnly # Generate the variants that are missing for images in test.
        $ {prog} staging ReplaceAll # Regenerate every variant for all images in staging.
        """.format(prog=parser.prog)
        parser.formatter_class = argparse.RawDescriptionHelpFormatter

        env_arg = parser.add_argument("environment", help="Environment")
        env_arg.completer = lambda **kwargs: env_folders(include_local=True)  # type: ignore[attr-defined]
        parser.add_argument(
            "mode",
            type=_normalize_mode,
            choices=AVAILABLE_MODES,
            help="Which images to generate variants for.",
        )
        parser.add_argument(
            "--version",
            help="Version of image-api to run, defaults to the version deployed in the environment.",
        )
        parser.add_argument(
            "--name",
            help="Name of the kubernetes job, defaults to a generated unique name.",
        )
        parser.add_argument(
            "--no-follow",
            action="store_true",
            default=False,
            help="Create the job and exit instead of streaming its logs.",
        )

    @staticmethod
    def help() -> str:
        return (
            "Run standalone image variant generation for image-api as a kubernetes job."
        )
