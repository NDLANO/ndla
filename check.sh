#!/bin/bash

EXIT_STATUS=0

poetry run ruff check . || EXIT_STATUS=$?
poetry run ruff format --check . || EXIT_STATUS=$?
poetry run mypy || EXIT_STATUS=$?
poetry run pytest || EXIT_STATUS=$?

exit $EXIT_STATUS
