import argparse
from unittest import mock

import pytest

from ..logs import Logs


def stern_command(argv: list[str]) -> list[str]:
    parser = argparse.ArgumentParser()
    Logs.add_args(parser)
    args = parser.parse_args(argv)
    with (
        mock.patch("pyshare.logs.logs.check_for_stern"),
        mock.patch("subprocess.Popen") as popen,
    ):
        Logs(args).read_kubernetes_logs(args.environment)
    command: list[str] = popen.call_args[0][0]
    return command


@pytest.mark.parametrize(
    "extra_args, expected",
    [
        ([], ["-A"]),
        (["--namespace", "edlib"], ["-n", "edlib"]),
        (["-N", "edlib", "-N", "default"], ["-n", "edlib", "-n", "default"]),
    ],
)
def test_stern_namespace_args(extra_args: list[str], expected: list[str]) -> None:
    cmd = stern_command(["test", "edlib", *extra_args])
    assert cmd[3 : 3 + len(expected)] == expected
    assert "-A" not in cmd[3 + len(expected) :]
