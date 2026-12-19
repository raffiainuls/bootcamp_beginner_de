"""Download the TransJakarta GTFS feed and load it unchanged into the ClickHouse bronze layer.

Flow:
1. Download the zip (or read a local zip with --source) into data/feeds/.
2. Hash the zip. The first 12 characters of the SHA-256 become the feed_version.
3. If that feed_version is already in bronze.raw_feed_versions, stop: nothing changed.
4. Otherwise load every .txt file into bronze.raw_<file> as String columns,
   then record the version in bronze.raw_feed_versions as the last step.

Usage:
    python ingestion/load_gtfs.py              # download, load only when the feed changed
    python ingestion/load_gtfs.py --force      # reload even if the version is already loaded
    python ingestion/load_gtfs.py --source path/to/file_gtfs.zip
"""

import argparse
import csv
import hashlib
import io
import os
import shutil
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import clickhouse_connect


PROJECT_DIR = Path(__file__).resolve().parents[1]
FEED_DIR = PROJECT_DIR / "data" / "feeds"
FEED_URL = os.getenv("GTFS_URL", "https://gtfs.transjakarta.co.id/files/file_gtfs.zip")
DATABASE = "bronze"
VERSIONS_TABLE = "raw_feed_versions"
WIB = ZoneInfo("Asia/Jakarta")


def get_client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "28123")),
        username=os.getenv("CLICKHOUSE_USER", "clickhousedev"),
        password=os.getenv("CLICKHOUSE_PASSWORD", "adminpass123"),
    )


def download_feed(source=None):
    """Return the path of the feed zip in data/feeds/, downloading it when no source is given."""
    FEED_DIR.mkdir(parents=True, exist_ok=True)
    target = FEED_DIR / "latest.zip"
    if source:
        if Path(source).resolve() != target.resolve():
            shutil.copyfile(source, target)
        print(f"Using local feed {source}")
    else:
        request = urllib.request.Request(FEED_URL, headers={"User-Agent": "bootcamp-gtfs-loader"})
        with urllib.request.urlopen(request, timeout=120) as response, target.open("wb") as file:
            shutil.copyfileobj(response, file)
        print(f"Downloaded {FEED_URL}")
    return target


def sha256_of(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_versions_table(client):
    client.command(f"CREATE DATABASE IF NOT EXISTS {DATABASE}")
    client.command(
        f"""CREATE TABLE IF NOT EXISTS {DATABASE}.{VERSIONS_TABLE} (
            feed_version String,
            sha256 String,
            source_url String,
            downloaded_at DateTime('Asia/Jakarta'),
            feed_published_at DateTime('Asia/Jakarta'),
            file_size_bytes UInt64,
            files_loaded UInt16
        )
        ENGINE = MergeTree()
        ORDER BY downloaded_at"""
    )


def version_exists(client, feed_version):
    result = client.query(
        f"SELECT count() FROM {DATABASE}.{VERSIONS_TABLE} WHERE feed_version = {{v:String}}",
        parameters={"v": feed_version},
    )
    return result.result_rows[0][0] > 0


def read_gtfs_file(archive, name):
    """Read one GTFS .txt file as a header and a list of string rows."""
    with archive.open(name) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        reader = csv.reader(text)
        header = [column.strip() for column in next(reader)]
        rows = [row + [""] * (len(header) - len(row)) for row in reader if row]
    return header, rows


def load_file(client, table, header, rows, feed_version, loaded_at):
    """Create or extend bronze.<table>, delete this version's old rows, then insert."""
    columns = ["feed_version", "loaded_at", *header]
    definition = ",\n".join(f"`{column}` String" for column in header)
    client.command(
        f"""CREATE TABLE IF NOT EXISTS {DATABASE}.{table} (
            feed_version String,
            loaded_at DateTime('Asia/Jakarta'),
            {definition}
        )
        ENGINE = MergeTree()
        ORDER BY feed_version"""
    )
    # A newer feed may add a column: add it instead of failing (schema drift).
    for column in header:
        client.command(f"ALTER TABLE {DATABASE}.{table} ADD COLUMN IF NOT EXISTS `{column}` String")

    # Rerunning the same version must not duplicate rows.
    client.command(
        f"DELETE FROM {DATABASE}.{table} WHERE feed_version = {{v:String}}",
        parameters={"v": feed_version},
    )
    data = [[feed_version, loaded_at, *row[: len(header)]] for row in rows]
    if data:
        client.insert(table, data, column_names=columns, database=DATABASE)
    print(f"  {DATABASE}.{table:<26} {len(data):>8,} rows")


def run(source=None, force=False):
    """Load the feed. Returns a dict describing what happened."""
    zip_path = download_feed(source)
    sha256 = sha256_of(zip_path)
    feed_version = sha256[:12]

    client = get_client()
    ensure_versions_table(client)

    if version_exists(client, feed_version) and not force:
        print(f"Feed version {feed_version} is already loaded. Nothing to do.")
        return {"feed_version": feed_version, "loaded": False}

    archived = FEED_DIR / f"{feed_version}.zip"
    shutil.copyfile(zip_path, archived)

    loaded_at = datetime.now(timezone.utc)
    with zipfile.ZipFile(archived) as archive:
        names = sorted(n for n in archive.namelist() if n.endswith(".txt") and "/" not in n)
        # Zip entry timestamps carry no timezone; the feed is published in WIB.
        published = max(datetime(*archive.getinfo(n).date_time, tzinfo=WIB) for n in names)
        print(f"Loading feed version {feed_version} ({len(names)} files, published {published:%Y-%m-%d})")
        for name in names:
            header, rows = read_gtfs_file(archive, name)
            load_file(client, f"raw_{Path(name).stem}", header, rows, feed_version, loaded_at)

    # Recording the version last works like a commit: a crashed load is retried next run.
    client.command(
        f"DELETE FROM {DATABASE}.{VERSIONS_TABLE} WHERE feed_version = {{v:String}}",
        parameters={"v": feed_version},
    )
    client.insert(
        VERSIONS_TABLE,
        [[feed_version, sha256, source or FEED_URL, loaded_at, published, archived.stat().st_size, len(names)]],
        column_names=["feed_version", "sha256", "source_url", "downloaded_at",
                      "feed_published_at", "file_size_bytes", "files_loaded"],
        database=DATABASE,
    )
    print(f"Feed version {feed_version} recorded in {DATABASE}.{VERSIONS_TABLE}")
    return {"feed_version": feed_version, "loaded": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", help="local GTFS zip instead of downloading")
    parser.add_argument("--force", action="store_true", help="reload even if this version is already loaded")
    args = parser.parse_args()
    try:
        run(source=args.source, force=args.force)
    except Exception as exc:
        print(f"Load failed: {exc}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
