import argparse
import os
import subprocess
import tempfile

from ...command import Command


class LoadImage(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Helper to load images into k3d cluster"
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "image_name", nargs="+", help="Name of the image to load into k3d"
        )

    @staticmethod
    def help() -> str:
        return "Helper to load images into k3d cluster"

    def get_image_platform(self, image_name: str) -> str:
        result = subprocess.run(
            [
                "docker",
                "image",
                "inspect",
                image_name,
                "--format",
                "{{.Os}}/{{.Architecture}}",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def load_image_into_k3d_cluster(self, image_name: str) -> None:
        print(f"Loading image '{image_name}' into k3d cluster '{self.cluster_name}'...")
        # `k3d image import <name>` fails on images with attestation manifests,
        # so we export a single-platform tarball and import that instead.
        platform = self.get_image_platform(image_name)
        with tempfile.TemporaryDirectory() as tmpdir:
            tarball = os.path.join(tmpdir, "image.tar")
            subprocess.run(
                [
                    "docker",
                    "save",
                    "--platform",
                    platform,
                    image_name,
                    "-o",
                    tarball,
                ],
                check=True,
            )
            subprocess.run(
                [
                    "k3d",
                    "image",
                    "import",
                    tarball,
                    "--cluster",
                    self.cluster_name,
                ],
                check=True,
            )
        print(
            f"Successfully loaded image '{image_name}' into k3d cluster '{self.cluster_name}'."
        )

    def start(self) -> None:
        self.cluster_name = "ndlalocal"
        image_names = self.args.image_name

        for image_name in image_names:
            self.load_image_into_k3d_cluster(image_name)
