#!/usr/bin/env bash
#
# Run the Student-Matchmaker application.
#
set -euo pipefail

# Resolve project root (directory that contains this script's parent).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${PROJECT_ROOT}"

CONFIG="config/matchmaker_app_config.json"

export PYTHONPATH="${PROJECT_ROOT}/src"

# Prefer pipenv if a Pipfile environment exists; otherwise use python3 directly.
if command -v pipenv >/dev/null 2>&1 && pipenv --venv >/dev/null 2>&1; then
    exec pipenv run python src/main.py -c "${CONFIG}"
else
    exec python3 src/main.py -c "${CONFIG}"
fi
