"""Dagster definitions for the Pertemuan 6 ELT pipeline.

Start the UI and scheduler (run from the pertemuan-6 folder):
    dagster dev -f orchestration/definitions.py

Asset graph shown in the UI:
    raw/facilities ─┐
    raw/products  ──┼─> stg_* (dbt views) ─> mart_* (dbt tables)
    raw/inventory ──┤
    raw/requests  ──┘
"""
import sys
from pathlib import Path

from dagster import (
    AssetExecutionContext,
    AssetSelection,
    DefaultScheduleStatus,
    Definitions,
    MaterializeResult,
    ScheduleDefinition,
    asset,
    define_asset_job,
)
from dagster_dbt import DbtCliResource, DbtProject, dbt_assets
from dotenv import load_dotenv

PIPELINE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(PIPELINE_DIR / ".env")  # dbt reads the same CH_* variables

sys.path.append(str(PIPELINE_DIR / "extract_load"))
import extract_load  # noqa: E402


# ---------------------------------------------------------------------------
# 1. Extract & Load: one asset per source table.
#    key_prefix "raw" + name "requests" = asset key raw/requests, the same key
#    dbt gives to source('raw', 'requests'). That is how Dagster knows the dbt
#    models come after these assets.
# ---------------------------------------------------------------------------
def make_raw_asset(table: str):
    @asset(
        name=table,
        key_prefix="raw",
        group_name="extract_load",
        description=f"Copy supply_app.{table} from PostgreSQL to raw.{table} in ClickHouse",
    )
    def _raw_table(context: AssetExecutionContext) -> MaterializeResult:
        rows = extract_load.run(table)
        context.log.info(f"raw.{table} now has {rows} rows")
        return MaterializeResult(metadata={"rows": rows})

    return _raw_table


raw_assets = [make_raw_asset(table) for table in extract_load.TABLES]


# ---------------------------------------------------------------------------
# 2. Transform: every dbt model becomes an asset, and every dbt test runs
#    right after the model it checks ("dbt build").
# ---------------------------------------------------------------------------
dbt_project = DbtProject(
    project_dir=PIPELINE_DIR / "dbt_project",
    profiles_dir=PIPELINE_DIR / "dbt_project",
)
dbt_project.prepare_if_dev()  # runs "dbt parse" when started with dagster dev


@dbt_assets(manifest=dbt_project.manifest_path)
def dbt_models(context: AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()


# ---------------------------------------------------------------------------
# 3. Automation: one job for the whole pipeline and a schedule for it.
# ---------------------------------------------------------------------------
elt_job = define_asset_job(name="elt_job", selection=AssetSelection.all())

elt_schedule = ScheduleDefinition(
    job=elt_job,
    cron_schedule="*/5 * * * *",          # every 5 minutes
    execution_timezone="Asia/Jakarta",
    default_status=DefaultScheduleStatus.STOPPED,  # switch it on in the UI
)

defs = Definitions(
    assets=[*raw_assets, dbt_models],
    jobs=[elt_job],
    schedules=[elt_schedule],
    resources={"dbt": DbtCliResource(project_dir=dbt_project)},
)
