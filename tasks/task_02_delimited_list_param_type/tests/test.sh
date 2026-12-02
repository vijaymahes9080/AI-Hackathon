#!/usr/bin/env bash
set -euo pipefail
cp /tests/test_delimited_list.py /app/tests/test_delimited_list.py
pytest -q
