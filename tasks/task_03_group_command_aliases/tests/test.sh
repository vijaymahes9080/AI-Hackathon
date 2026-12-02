#!/usr/bin/env bash
set -euo pipefail
cp /tests/test_group_aliases.py /app/tests/test_group_aliases.py
pytest -q
