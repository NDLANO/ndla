import argparse
import subprocess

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

    def load_image_into_k3d_cluster(self, image_name: str) -> None:
        print(f"Loading image '{image_name}' into k3d cluster '{self.cluster_name}'...")
        subprocess.run(
            [
                "k3d",
                "image",
                "import",
                image_name,
                "--cluster",
                self.cluster_name,
                "--mode",
                "direct",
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
