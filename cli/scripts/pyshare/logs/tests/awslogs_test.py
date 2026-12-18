import argparse
import io
import json
import subprocess
from typing import Any
from unittest import mock

import pytest

from ..logs import Logs


def make_logs(argv: list[str]) -> Logs:
    parser = argparse.ArgumentParser()
    Logs.add_args(parser)
    return Logs(parser.parse_args(argv))


def fake_process(stdout: bytes, stderr: bytes) -> Any:
    p = mock.Mock(spec=subprocess.Popen)
    p.stdout = io.BytesIO(stdout)
    p.stderr = io.BytesIO(stderr)
    return p


def test_parse_awslogs_line_with_merged_json() -> None:
    data = {"message": "hello", "level": "WARN"}
    record = {"data": data, "kubernetes": {"pod_name": "article-api-abc"}}
    line = json.dumps(record).encode()

    log_line = make_logs(["prod", "article-api", "--aws"]).parse_awslogs_line(line)

    assert log_line.pod_name == "article-api-abc"
    assert json.loads(log_line.message) == data


def test_parse_awslogs_line_with_raw_log() -> None:
    record = {"log": "plain text", "kubernetes": {"pod_name": "nodebb-abc"}}
    line = json.dumps(record).encode()

    log_line = make_logs(["prod", "nodebb", "--aws"]).parse_awslogs_line(line)

    assert log_line.pod_name == "nodebb-abc"
    assert log_line.message == "plain text"


@pytest.mark.parametrize(
    "stdout, expected_stderr",
    [
        (b"", b"log group does not exist\n"),
        (b"some line\n", b""),
    ],
)
def test_read_process_shows_awslogs_stderr_only_without_output(
    stdout: bytes, expected_stderr: bytes, capsysbinary: pytest.CaptureFixture[bytes]
) -> None:
    logs = make_logs(["prod", "article-api", "--aws"])
    p = fake_process(stdout, b"log group does not exist\n")

    lines = list(logs.read_process(p))

    assert b"".join(lines) == stdout
    assert capsysbinary.readouterr().err == expected_stderr
