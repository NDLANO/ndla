import subprocess
import argparse
import sys
import os

ndla_home_path = os.environ.get("NDLA_HOME")
user_home_path = os.path.expanduser("~")
fp_path = f"{ndla_home_path}/frontend-packages"


def _convert_package_names(packages):
    return [f"@{x.replace('-', '/', 1)}" if "ndla" in x else f"@ndla/{x}" for x in packages]


def _unlink_packages(path):
    subprocess.call(["yarn", "unlink"], cwd=path)


def _link_packages(path, packages=[]):
    yarn_link = ["yarn", "link"]
    subprocess.call([*yarn_link, *packages], cwd=path)


def _install_packages(path):
    subprocess.call(["yarn", "install"], cwd=path)


def _clean_install_packages(path):
    subprocess.call(["yarn", "install", "--force"], cwd=path)


def run_link_packages(args, default_packages):
    target_path = f"{ndla_home_path}/{args.target}"

    # step 1:
    # Link default node_modules packages and their @types equivalent, in frontend-packages
    for package in default_packages:
        _link_packages(f"{fp_path}/node_modules/{package}")

    # step 2:
    # Link all packages chosen by the user in frontend-packages
    for package in args.packages:
        _link_packages(f"{fp_path}/packages/{package}")

    # step 3:
    # Connect all previously linked packages with the target application
    converted_package_names = _convert_package_names(args.packages)
    all_packages = converted_package_names + default_packages
    _link_packages(f"{target_path}", all_packages)

    # step 4:
    # Run yarn install in frontend-packages
    _install_packages(fp_path)

    # step 5:
    # Run yarn install in the target application
    _install_packages(target_path)


def run_unlink_packages(args, default_packages):
    target_path = f"{ndla_home_path}/{args.target}"

    # step 1:
    # Unlink default node_modules packages and their @types equivalent, in frontend-packages
    for package in default_packages:
        _unlink_packages(f"{fp_path}/node_modules/{package}")

    # step 2:
    # Unlink all packages chosen by the user in frontend-packages
    for package in args.unlink:
        _unlink_packages(f"{fp_path}/packages/{package}")

    # step 3:
    # Run clean install in frontend-packages
    _clean_install_packages(fp_path)

    # step 4:
    # Run clean install in the target application
    _clean_install_packages(target_path)


def _cleanse_me_oh_father_for_i_have_sinned():
    print("Symlinks before cleansing: ")
    subprocess.call("ls", cwd=f"{user_home_path}/.config/yarn/link")
    subprocess.call(["rm", "-r", "link/"], cwd=f"{user_home_path}/.config/yarn")


def main(main_args):
    node_modules_packages = ["react", "react-dom", "react-router", "react-router-dom"]
    types = [f"@types/{x}" for x in node_modules_packages]
    default_packages = node_modules_packages + types

    def parse_args(args):
        prog = "ndla link"
        parser = argparse.ArgumentParser(
            prog=prog,
            description="Script for linking frontend-packages locally. Default packages linked are: react, react-dom, "
                        "react-router, react-router-dom and their @types equivalents",
            epilog="""Examples:
        $ {prog} <target> -p <package-1> -p <package-2> ...
        $ {prog} editorial-frontend -p button -p ndla-modal -p ndla-i18n
        $ {prog} editorial-frontend -u botton -u ndla-modal -u ndla-i18n
        """.format(prog=prog),
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        parser.add_argument('target',
                            help='Target application, ex: editorial-frontend | ndla-frontend | listing-frontend')
        parser.add_argument('-p', '--packages',
                            help='Packages to link, ex: button | ndla-ui | ndla-i18n. Can be specified multiple times.',
                            action="append")
        parser.add_argument('-u', '--unlink',
                            help='Unlink previously linked packages. Can be specified multiple times.', action="append")
        parser.add_argument('-c', '--cleanse',
                            help='Removes all symlinks that have been made by yarn-link.', action="store_true")

        return parser.parse_args(args)

    args = parse_args(main_args[1:])

    if args.packages:
        run_link_packages(args, default_packages)

    if args.unlink:
        run_unlink_packages(args, default_packages)

    if args.cleanse:
        _cleanse_me_oh_father_for_i_have_sinned()


if __name__ == '__main__':
    main(sys.argv[1:])
