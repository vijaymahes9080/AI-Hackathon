#!/usr/bin/env bash
set -euo pipefail
cp /tests/test_structured_help.py /app/tests/test_structured_help.py
pytest -q
