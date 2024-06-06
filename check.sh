#!/bin/bash

set -ex

poetry run ruff check -e .
poetry run ruff format --check .
poetry run mypy
poetry run pytest
