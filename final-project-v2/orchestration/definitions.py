"""Dagster orchestration for the TransJakarta GTFS final project (v2)."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import clickhouse_connect
from dagster import (
    Config,
    DefaultScheduleStatus,
    Definitions,
    In,
    Nothing,
    Out,
    Output,
    RetryPolicy,
    ScheduleDefinition,
    job,
    op,
)

PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from ingestion.load_gtfs import run as load_feed  # noqa: E402

DBT_DIR = PROJECT_DIR / "dbt"
RETRY_POLICY = RetryPolicy(max_retries=2, delay=10)


def run_command(context, command):
    """Run a command while forwarding stdout and stderr to Dagster logs."""
    context.log.info("Running: %s", " ".join(command))
    process = subprocess.Popen(
        command,
        cwd=PROJECT_DIR,
        env=os.environ.copy(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    if process.stdout:
        for line in process.stdout:
            context.log.info(line.rstrip())
    return_code = process.wait()
    if return_code != 0:
        raise RuntimeError(f"Command failed with exit code {return_code}: {' '.join(command)}")


def dbt_command(*arguments):
    executable = shutil.which("dbt")
    base = [executable] if executable else [sys.executable, "-m", "dbt.cli.main"]
    return [*base, *arguments, "--project-dir", str(DBT_DIR), "--profiles-dir", str(DBT_DIR)]


def clickhouse_client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "28123")),
        username=os.getenv("CLICKHOUSE_USER", "clickhousedev"),
        password=os.getenv("CLICKHOUSE_PASSWORD", "adminpass123"),
    )


class FeedConfig(Config):
    # Set to true in the Launchpad to reload a feed version that is already in bronze.
    force: bool = False


@op(
    out={
        "new_feed": Out(str, is_required=False, description="Emitted only when a new feed version was loaded"),
        "no_change": Out(str, is_required=False, description="Emitted when the feed is unchanged"),
    },
    retry_policy=RETRY_POLICY,
    tags={"layer": "bronze"},
)
def load_bronze(context, config: FeedConfig):
    """Download the GTFS zip and load it into bronze.raw_* only when its hash is new."""
    result = load_feed(force=config.force)
    metadata = {"feed_version": result["feed_version"], "loaded": result["loaded"]}
    output_name = "new_feed" if result["loaded"] else "no_change"
    yield Output(result["feed_version"], output_name=output_name, metadata=metadata)


@op(ins={"feed_version": In(str)}, tags={"layer": "bronze"})
def skip_unchanged_feed(context, feed_version):
    """End the run quietly: silver and gold already describe this feed version."""
    context.log.info("Feed version %s is already processed. Silver and gold are skipped.", feed_version)


@op(ins={"feed_version": In(str)}, out=Out(Nothing), retry_policy=RETRY_POLICY, tags={"layer": "silver"})
def build_silver(context, feed_version):
    """Clean and type the GTFS tables with dbt."""
    context.log.info("Building silver for feed version %s", feed_version)
    run_command(context, dbt_command("run", "--select", "path:models/silver"))


@op(ins={"start": In(Nothing)}, out=Out(Nothing), retry_policy=RETRY_POLICY, tags={"layer": "gold"})
def build_gold(context):
    """Build the analyst-facing marts with dbt."""
    run_command(context, dbt_command("run", "--select", "path:models/gold"))


@op(ins={"start": In(Nothing)}, out=Out(Nothing), tags={"quality": "dbt"})
def run_data_tests(context):
    """Run dbt tests. Tests with severity warn are logged but do not fail the run."""
    run_command(context, dbt_command("test"))


@op(ins={"start": In(Nothing)}, tags={"quality": "warehouse"})
def validate_warehouse(context):
    """Check that no rows were lost from bronze to silver and that every mart has data."""
    client = clickhouse_client()
    latest = client.query(
        "SELECT feed_version FROM silver.stg_feed_versions WHERE version_rank = 1"
    ).result_rows[0][0]

    counts = {}
    for name in ["routes", "stops", "trips", "stop_times"]:
        bronze = client.query(
            f"SELECT count() FROM bronze.raw_{name} WHERE feed_version = {{v:String}}",
            parameters={"v": latest},
        ).result_rows[0][0]
        silver = client.query(
            f"SELECT count() FROM silver.stg_{name} WHERE feed_version = {{v:String}}",
            parameters={"v": latest},
        ).result_rows[0][0]
        counts[f"bronze.raw_{name}"] = bronze
        counts[f"silver.stg_{name}"] = silver
        if bronze != silver:
            raise RuntimeError(f"{name}: bronze has {bronze} rows but silver has {silver}")

    marts = ["mart_route_summary", "mart_route_hourly_frequency", "mart_service_type_summary",
             "mart_stop_connectivity", "mart_feed_changes"]
    for mart in marts:
        counts[f"gold.{mart}"] = client.query(f"SELECT count() FROM gold.{mart}").result_rows[0][0]

    # mart_feed_changes may be empty: there is nothing to compare until a second version arrives.
    empty = [m for m in marts if m != "mart_feed_changes" and counts[f"gold.{m}"] == 0]
    if empty:
        raise RuntimeError(f"Empty marts: {', '.join(empty)}")
    if counts["gold.mart_route_summary"] != counts["silver.stg_routes"]:
        raise RuntimeError("mart_route_summary must have exactly one row per route")

    context.add_output_metadata({"feed_version": latest, **counts})
    context.log.info("Warehouse validation passed for feed version %s", latest)


@op(out=Out(str), tags={"layer": "silver"})
def use_loaded_feed(context):
    """Start a transform-only run from the newest feed version already in bronze."""
    rows = clickhouse_client().query(
        "SELECT feed_version FROM bronze.raw_feed_versions ORDER BY downloaded_at DESC LIMIT 1"
    ).result_rows
    if not rows:
        raise RuntimeError("bronze.raw_feed_versions is empty: run transjakarta_gtfs_elt_job first")
    return rows[0][0]


@job(description="Download the TransJakarta GTFS feed and, if it changed, rebuild silver and gold.")
def transjakarta_gtfs_elt_job():
    new_feed, no_change = load_bronze()
    skip_unchanged_feed(no_change)
    validate_warehouse(run_data_tests(build_gold(build_silver(new_feed))))


@job(description="Rebuild silver and gold from bronze without downloading, e.g. after changing a dbt model.")
def transjakarta_transform_only_job():
    validate_warehouse(run_data_tests(build_gold(build_silver(use_loaded_feed()))))


daily_feed_check_schedule = ScheduleDefinition(
    name="daily_feed_check_schedule",
    job=transjakarta_gtfs_elt_job,
    cron_schedule="0 5 * * *",
    execution_timezone="Asia/Jakarta",
    default_status=DefaultScheduleStatus.STOPPED,
)


defs = Definitions(
    jobs=[transjakarta_gtfs_elt_job, transjakarta_transform_only_job],
    schedules=[daily_feed_check_schedule],
)


if __name__ == "__main__":
    print("Dagster definitions loaded:", transjakarta_gtfs_elt_job.name, transjakarta_transform_only_job.name)
