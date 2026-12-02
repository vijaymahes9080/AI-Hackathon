#!/usr/bin/env bash
set -euo pipefail
cp /tests/test_multi_auto_envvar_prefix.py /app/tests/test_multi_auto_envvar_prefix.py
pytest -q
