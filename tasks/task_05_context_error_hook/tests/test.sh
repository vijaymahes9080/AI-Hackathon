#!/usr/bin/env bash
set -euo pipefail
cp /tests/test_context_error_hook.py /app/tests/test_context_error_hook.py
pytest -q
