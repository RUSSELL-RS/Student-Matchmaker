#!/usr/bin/env bash
#
# Run the Student-Matchmaker unit test suite.
#
# The tests mock the persistence layer, so no database connection is
# required. Any extra arguments are passed through to pytest, e.g.:
#
#   ./bin/test.sh -k match_request -v
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${PROJECT_ROOT}"
export PYTHONPATH="${PROJECT_ROOT}/src"

if command -v pipenv >/dev/null 2>&1 && pipenv --venv >/dev/null 2>&1; then
    exec pipenv run pytest tests "$@"
else
    exec python3 -m pytest tests "$@"
fi
