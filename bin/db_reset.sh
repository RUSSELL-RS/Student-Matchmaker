#!/usr/bin/env bash
#
# Reset the Student-Matchmaker database: drop it entirely, then re-create
# schema and reload seed data. Same env-var overrides as db_init.sh.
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

echo "Dropping database (${SQL_DIR}/99_reset.sql)..."
mysql "${MYSQL_ARGS[@]}" < "${SQL_DIR}/99_reset.sql"

echo "Re-initializing..."
"${SCRIPT_DIR}/db_init.sh"

echo "Database reset complete."
