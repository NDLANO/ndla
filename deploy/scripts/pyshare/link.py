import argparse
import os
import subprocess

from . import ndla_settings as settings
from . import ndla_utils as utils
from .command import Command

ndla_home_path = settings.ndla_home_path
user_home_path = os.path.expanduser("~")
fp_path = f"{ndla_home_path}/frontend-packages"


def _convert_package_names(packages: list[str]) -> list[str]:
    return [
        f"@{x.replace('-', '/', 1)}" if "ndla" in x else f"@ndla/{x}" for x in packages
    ]


def _unlink_packages(path: str) -> None:
    subprocess.call(["yarn", "unlink"], cwd=path)


def _link_packages(path: str, packages: list[str] | None = None) -> None:
    yarn_link = ["yarn", "link"]
    subprocess.call([*yarn_link, *(packages or [])], cwd=path)


def _install_packages(path: str) -> None:
    subprocess.call(["yarn", "install"], cwd=path)


def _clean_install_packages(path: str) -> None:
    subprocess.call(["yarn", "install", "--force"], cwd=path)


def run_link_packages(args: argparse.Namespace, default_packages: list[str]) -> None:
    if not args.target:
        utils.fail_with_message("Linking requires a target")
    target_path = f"{ndla_home_path}/{args.target}"

    # step 1:
    # Link default node_modules packages and their @types equivalent, in frontend-packages
    utils.milestone_message("Linking packages in frontend-packages")
    for package in default_packages:
        _link_packages(f"{fp_path}/node_modules/{package}")

    # step 2:
    # Link all packages chosen by the user in frontend-packages
    for package in args.link:
        _link_packages(f"{fp_path}/packages/{package}")

    # step 3:
    # Connect all previously linked packages with the target application
    utils.milestone_message(f"Linking packages with {args.target}")
    converted_package_names = _convert_package_names(args.link)
    all_packages = converted_package_names + default_packages
    _link_packages(f"{target_path}", all_packages)

    # step 4:
    # Run yarn install in frontend-packages
    utils.milestone_message("Installing packages in frontend-packages")
    _install_packages(fp_path)

    # step 5:
    # Run yarn install in the target application
    utils.milestone_message(f"Installing packages in {args.target}")
    _install_packages(target_path)


def run_unlink_packages(args: argparse.Namespace, default_packages: list[str]) -> None:
    target_path = f"{ndla_home_path}/{args.target}"

    # step 1:
    # Unlink default node_modules packages and their @types equivalent, in frontend-packages
    utils.milestone_message("Unlinking packages from frontend-packages")
    for package in default_packages:
        _unlink_packages(f"{fp_path}/node_modules/{package}")

    # step 2:
    # Unlink all packages chosen by the user in frontend-packages
    for package in args.unlink:
        _unlink_packages(f"{fp_path}/packages/{package}")

    # step 3:
    # Run clean install in frontend-packages
    utils.milestone_message("Clean installing packages in frontend-packages")
    _clean_install_packages(fp_path)

    # step 4:
    # Run clean install in the target application
    utils.milestone_message(f"Clean installing packages in {args.target}")
    _clean_install_packages(target_path)


def _cleanse_me_oh_father_for_i_have_sinned() -> None:
    if not os.path.isdir(f"{user_home_path}/.config/yarn/link"):
        utils.milestone_message("Your symlink folder is empty. Nothing to cleanse.")
        return

    utils.info_message("Symlinks found in your folder: ")
    subprocess.call("ls", cwd=f"{user_home_path}/.config/yarn/link")

    utils.warning_message("This operation will delete your symlink folder")
    if not utils.confirm("Continue anyway?"):
        return

    subprocess.call(["rm", "-r", "link/"], cwd=f"{user_home_path}/.config/yarn")


class Link(Command):
    def start(self) -> None:
        node_modules_packages = ["react", "react-dom"]
        routing_packages = [
            "react-router",
            "react-router-dom",
            "react-helmet-async",
            "i18next",
            "react-i18next",
            "@emotion/react",
            "@emotion/styled",
        ]
        types = [f"@types/{x}" for x in node_modules_packages]
        default_packages = node_modules_packages + routing_packages + types

        if self.args.node:
            default_packages = list(set(default_packages + self.args.node))

        if self.args.link:
            run_link_packages(self.args, default_packages)

        if self.args.unlink:
            run_unlink_packages(self.args, default_packages)

        if self.args.cleanse:
            _cleanse_me_oh_father_for_i_have_sinned()

        if self.args.all:
            path = f"{fp_path}/packages"
            packages = [
                x
                for x in os.listdir(path)
                if os.path.isdir(os.path.join(path, x)) and x != "eslint-config-ndla"
            ]
            self.args.link = packages
            run_link_packages(self.args, default_packages)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Script for linking frontend-packages locally. Default packages linked are: react, react-dom, react-router, react-router-dom, react-helmet-async"
        parser.epilog = f"""Examples:
        $ {parser.prog} <target> -l <package-1> -l <package-2> ...
        $ {parser.prog} editorial-frontend -l button -l ndla-modal -l ndla-i18n
        $ {parser.prog} editorial-frontend -u button -u ndla-modal -u ndla-i18n
        $ {parser.prog} ndla-frontend -l button -l ndla-i18n -n apollo -n is-number # Link 2 packages from frontend-packages and link 2 additional packages from node_modules
        $ {parser.prog} ndla-frontend -u button -u ndla-i18n -n apollo -n is-number # Unlink 2 packages from frontend-packages and unlink those additional 2 packages from node_modules
        $ {parser.prog} -c
        """
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "target",
            nargs="?",
            help="Target application, ex: editorial-frontend | ndla-frontend | listing-frontend",
        )
        parser.add_argument(
            "-l",
            "--link",
            help="NDLA Packages to link, ex: button | ndla-ui | ndla-i18n. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "-u",
            "--unlink",
            help="Unlink previously linked NDLA packages. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "-n",
            "--node",
            help="Additional node_modules packages to link/unlink besides default packages. Can only "
            "be used in addition to -l or -u command. Can be specified multiple times.",
            action="append",
        )
        parser.add_argument(
            "-c",
            "--cleanse",
            help="Removes all symlinks that have been made by yarn-link.",
            action="store_true",
        )
        parser.add_argument(
            "-a", "--all", help="Links all packages", action="store_true"
        )

    @staticmethod
    def help() -> str:
        return "Link local packages from frontend-packages to target application"
