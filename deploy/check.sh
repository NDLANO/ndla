#!/bin/bash

EXIT_STATUS=0

uv run ruff check . || EXIT_STATUS=$?
uv run ruff format --check . || EXIT_STATUS=$?
uv run zuban check --pretty || EXIT_STATUS=$?
uv run pytest || EXIT_STATUS=$?

exit $EXIT_STATUS
