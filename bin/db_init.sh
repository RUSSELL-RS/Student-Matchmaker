#!/usr/bin/env bash
#
# Initialize the Student-Matchmaker database: create schema, then load seed data.
#
# Connection settings default to the values in
# config/matchmaker_app_config.json and can be overridden with env vars:
#
#   DB_HOST=localhost DB_PORT=3306 DB_USER=root DB_PASS=secret ./bin/db_init.sh
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SQL_DIR="${PROJECT_ROOT}/sql"

DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-3306}"
DB_USER="${DB_USER:-root}"
DB_PASS="${DB_PASS:-}"

MYSQL_ARGS=(-h "${DB_HOST}" -P "${DB_PORT}" -u "${DB_USER}")
if [[ -n "${DB_PASS}" ]]; then
    MYSQL_ARGS+=(-p"${DB_PASS}")
fi

echo "Applying schema (${SQL_DIR}/01_schema.sql)..."
mysql "${MYSQL_ARGS[@]}" < "${SQL_DIR}/01_schema.sql"

echo "Loading seed data (${SQL_DIR}/02_seed.sql)..."
mysql "${MYSQL_ARGS[@]}" < "${SQL_DIR}/02_seed.sql"

echo "Database 'student_matchmaker' initialized successfully."
