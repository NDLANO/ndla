import sys
import os
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple, Optional
from shutil import which

has_difftastic = which("difft")


def run_diff_command(old: str, new: str) -> subprocess.Popen[bytes]:
    if has_difftastic:
        return subprocess.Popen(["difft", "--display=side-by-side-show-both", old, new])
    return subprocess.Popen(["git", "--no-pager", "diff", old, new])


def get_file_at_commit(filename: str, commit: Optional[str]) -> bytes:
    try:
        if not commit:
            with open(filename, 'rb') as fp:
                file_content = fp.read()
        else:
            file_content = subprocess.check_output(["git", "show", f"{commit}:{filename}"])
        if not filename.endswith('.gpg'):
            return file_content
    except subprocess.CalledProcessError:
        return b""

    print(f"Decrypting: {commit}:{filename}")
    decrypted_file = subprocess.check_output(["gpg", "--decrypt"], input=file_content, stderr=subprocess.PIPE)
    return decrypted_file


def put_file_at(filename: str, commit: Optional[str], new_path) -> str:
    content = get_file_at_commit(filename, commit)

    # strip off .gpg if it's there
    if filename.endswith('.gpg'):
        new_path = new_path[:-4]

    new_dir = Path(os.path.dirname(new_path))
    new_dir.mkdir(parents=True, exist_ok=True)

    with open(new_path, 'wb') as fp:
        fp.write(content)

    return new_path


def parse_arguments(args) -> Tuple[str, Optional[str]]:
    def print_help():
        print(f"Usage:\n\t{args[0]} [<old-commit>] [<new-commit>]")

    if '-h' in args or '--help' in args:
        print_help()
        sys.exit(1)

    if len(args) == 2:
        old_commit = args[1]
        new_commit = None
    elif len(args) == 3:
        old_commit = args[1]
        new_commit = args[2]
    elif len(args) == 1:
        old_commit = "HEAD"
        new_commit = None
    else:
        print_help()
        sys.exit(1)

    return old_commit, new_commit


def build_filename_diff_list(old_commit: str, new_commit: Optional[str]) -> List[str]:
    if new_commit is None:
        return str(subprocess.check_output(["git", "diff", "--name-only", old_commit]), 'utf-8').splitlines()
    return str(subprocess.check_output(["git", "diff", "--name-only", old_commit, new_commit]), 'utf-8').splitlines()


def main(args):
    old_commit, new_commit = parse_arguments(args)

    file_names = build_filename_diff_list(old_commit, new_commit)

    with tempfile.TemporaryDirectory() as tmpdirname:
        old_path = os.path.join(tmpdirname, "old")
        new_path = os.path.join(tmpdirname, "new")

        to_diff: List[Tuple[str, str]] = []

        for fn in file_names:
            old = os.path.join(old_path, fn)
            new = os.path.join(new_path, fn)
            old_x = put_file_at(fn, old_commit, old)
            new_x = put_file_at(fn, new_commit, new)
            to_diff.append((old_x, new_x))
        print("------\nDecryption done, diff below:\n\n-------")

        for (old, new) in to_diff:
            p = run_diff_command(old, new)
        p.wait()

if __name__ == '__main__':
    main(sys.argv[1:])

