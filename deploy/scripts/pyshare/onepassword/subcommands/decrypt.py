import argparse
import os
import subprocess

from pyshare.onepassword.util.util import (
    decrypted_file_is_out_of_date,
    find_encrypted_files,
    with_extension,
    without_extension,
)

from ...command import Command
from ...ndla_settings import ndla_deploy_path
from ...ndla_utils import (
    error_message,
    fail_with_message,
    info_message,
    milestone_message,
)


class Decrypt(Command):
    def __init__(self, args: argparse.Namespace):
        super().__init__(args)

    @staticmethod
    def add_args(parser: argparse.ArgumentParser) -> None:
        parser.description = "Decrypt / inject 1password secrets"
        parser.formatter_class = argparse.RawDescriptionHelpFormatter
        parser.add_argument(
            "secret_file", nargs="*", help="Optional file(s) to decrypt / inject"
        )
        parser.add_argument(
            "--force-reload",
            "-f",
            action="store_true",
            help="Fetch and reload secrets from 1password even if the decrypted files are already up to date.",
        )

    @staticmethod
    def help() -> str:
        return "Decrypt / inject 1password secrets"

    def decrypt_single_file(self, input_path: str) -> None:
        op_path = with_extension(input_path)
        decrypted_path = without_extension(input_path)

        if not os.path.exists(op_path):
            return error_message(f"Encrypted input file does not exist: {op_path}")

        if not self.args.force_reload and not decrypted_file_is_out_of_date(op_path):
            info_message(f"Skipping decryption for up to date file: {decrypted_path}")
            return None

        info_message(f"Decrypting file: {op_path} -> {decrypted_path}")
        cmd = [
            "op",
            "inject",
            "--force",
            "--in-file",
            op_path,
            "--out-file",
            decrypted_path,
        ]
        subprocess.run(cmd, check=True)
        return None

    def derive_encrypted_file_from_path(self, path: str) -> str:
        """This function tries to derive a single encrypted file path from a given input path with some complicated heuristics.
        The input path can be:
            - An absolute path to the encrypted file
            - A path relative to the ndla_deploy_path
            - A suffix of the encrypted file path (e.g., just the filename)
        """
        normalized_input = os.path.normpath(os.path.expanduser(path))
        input_with_ext = os.path.normpath(with_extension(normalized_input))

        if os.path.isabs(input_with_ext) and os.path.exists(input_with_ext):
            return input_with_ext

        relative_to_deploy = os.path.join(ndla_deploy_path, input_with_ext)
        if os.path.exists(relative_to_deploy):
            return relative_to_deploy

        not_relative = os.path.abspath(input_with_ext)
        if os.path.exists(not_relative):
            return not_relative

        return self.search_for_non_perfect_encrypted_file_match(path, input_with_ext)

    def search_for_non_perfect_encrypted_file_match(
        self, path: str, input_with_ext: str
    ) -> str:
        """Search for encrypted files that match the given input path using suffix matching."""
        encrypted_files = find_encrypted_files()
        suffixes = {
            input_with_ext.lstrip(os.sep),
            os.path.basename(input_with_ext),
        }

        matches: set[str] = set()
        for encrypted_file in encrypted_files:
            normalized_encrypted = os.path.normpath(encrypted_file)
            rel_encrypted = os.path.normpath(
                os.path.relpath(normalized_encrypted, ndla_deploy_path)
            )

            if any(
                normalized_encrypted.endswith(suffix) or rel_encrypted.endswith(suffix)
                for suffix in suffixes
            ):
                matches.add(normalized_encrypted)

        if len(matches) == 1:
            return matches.pop()

        if len(matches) == 0:
            fail_with_message(
                f"Could not find encrypted file matching '{path}'. "
                f"Provide an absolute path or one relative to {ndla_deploy_path}."
            )

        formatted_matches = "\n - ".join(matches)
        fail_with_message(
            f"Multiple encrypted files match '{path}'. Please provide a more specific path.\n - {formatted_matches}"
        )

        raise RuntimeError(
            "Unreachable code reached in derive_encrypted_file_from_path"
        )

    def start(self) -> None:
        milestone_message("Starting OnePassword decryption / injection process.")

        files_to_decrypt: list[str] = []
        if not self.args.secret_file:
            files_to_decrypt = find_encrypted_files()
        else:
            for input_path in self.args.secret_file:
                encrypted_file = self.derive_encrypted_file_from_path(input_path)
                files_to_decrypt.append(encrypted_file)

        for encrypted_file in files_to_decrypt:
            self.decrypt_single_file(encrypted_file)
