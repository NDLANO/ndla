#!/bin/bash

EXIT_STATUS=0

uv run ruff check . ../infra || EXIT_STATUS=$?
uv run ruff format --check . ../infra || EXIT_STATUS=$?
uv run zuban check --pretty . ../infra || EXIT_STATUS=$?
uv run pytest || EXIT_STATUS=$?

exit $EXIT_STATUS
