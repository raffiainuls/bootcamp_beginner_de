#!/usr/bin/env bash
# Run the pipeline from the host without the Dagster UI.
# Extra arguments go to the loader, e.g. --force or --source path/to/file_gtfs.zip
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

docker compose up -d clickhouse
python3 ingestion/load_gtfs.py "$@"
if command -v dbt >/dev/null 2>&1; then
  DBT_CMD=(dbt)
else
  DBT_CMD=(python3 -m dbt.cli.main)
fi
"${DBT_CMD[@]}" build --project-dir dbt --profiles-dir dbt
