#!/usr/bin/env python3
"""Read-only parity check between controller progress and persisted Neon cursors."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


def positive_int(value: Any, label: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{label} must be a positive integer")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a positive integer") from exc
    if parsed < 1:
        raise ValueError(f"{label} must be a positive integer")
    return parsed


def _cursor_map_for_workers(
    workers: Any,
    count: int,
    namespace: str,
    label: str,
) -> dict[str, str]:
    keys = {str(index) for index in range(count)}
    if not isinstance(workers, dict) or set(workers) != keys:
        raise ValueError(f"{label} must contain exactly {count} worker states")
    expected: dict[str, str] = {}
    for index in range(count):
        state = workers[str(index)]
        if not isinstance(state, dict):
            raise ValueError(f"{label} worker {index} state is invalid")
        start = positive_int(state.get("cursor_start"), f"worker {index} cursor_start")
        end = positive_int(state.get("cursor_end"), f"worker {index} cursor_end")
        summary = state.get("summary")
        if not isinstance(summary, str):
            raise ValueError(f"{label} worker {index} summary is missing")
        if f"[mode=cursor shard={index}/{count}]" not in summary:
            raise ValueError(f"{label} worker {index} summary has the wrong partition marker")
        match = re.search(r"cursor\s+(\d+)->(\d+)", summary)
        if match is None or int(match.group(1)) != start or int(match.group(2)) != end:
            raise ValueError(f"{label} worker {index} summary cursor differs from progress")
        expected[f"{namespace}_{index}"] = str(end)
    return expected


def expected_cursors(progress: dict[str, Any], config: dict[str, Any]) -> dict[str, str]:
    source_count = positive_int(config.get("migration_from_count"), "migration_from_count")
    target_count = positive_int(config.get("worker_count"), "worker_count")
    source_namespace = config.get("migration_from_namespace")
    target_namespace = config.get("cursor_namespace")
    for name, namespace in (
        ("migration_from_namespace", source_namespace),
        ("cursor_namespace", target_namespace),
    ):
        if not isinstance(namespace, str) or not re.fullmatch(r"[A-Za-z0-9_]{1,80}", namespace):
            raise ValueError(f"{name} is invalid")
    if target_count <= source_count or target_count % source_count:
        raise ValueError("target worker count is not a strict multiple of source worker count")
    if progress.get("status") != "running":
        raise ValueError("cursor parity requires running progress")
    positive_int(progress.get("last_run_id"), "last_run_id")

    current_count = positive_int(progress.get("worker_count", source_count), "worker_count")
    current_namespace = progress.get("cursor_namespace", source_namespace)
    if current_count == source_count and current_namespace == source_namespace:
        return _cursor_map_for_workers(
            progress.get("latest_workers"),
            source_count,
            source_namespace,
            "latest_workers",
        )

    if current_count != target_count or current_namespace != target_namespace:
        raise ValueError("progress worker count/namespace is not a recognized migration state")

    migration = progress.get("partition_migration")
    if not isinstance(migration, dict):
        raise ValueError("migrated progress lacks partition_migration metadata")
    if migration.get("from_worker_count") != source_count:
        raise ValueError("partition_migration source count differs from config")
    if migration.get("to_worker_count") != target_count:
        raise ValueError("partition_migration target count differs from config")
    if migration.get("from_namespace") != source_namespace:
        raise ValueError("partition_migration source namespace differs from config")
    if migration.get("to_namespace") != target_namespace:
        raise ValueError("partition_migration target namespace differs from config")

    latest = progress.get("latest_workers")
    latest_keys = set(latest) if isinstance(latest, dict) else set()
    target_keys = {str(index) for index in range(target_count)}
    if latest_keys == target_keys:
        return _cursor_map_for_workers(latest, target_count, target_namespace, "latest_workers")
    if latest_keys == set():
        # The progress-schema commit may have landed but the first target
        # writer may not have started yet. In that one recovery window, verify
        # the unchanged old five persisted keys against the archived worker logs.
        source_snapshot = progress.get("previous_latest_workers")
        return _cursor_map_for_workers(
            source_snapshot,
            source_count,
            source_namespace,
            "previous_latest_workers",
        )
    raise ValueError("latest_workers is neither a complete source nor target partition set")


def validate_rows(
    progress: dict[str, Any],
    config: dict[str, Any],
    actual: dict[str, Any],
) -> None:
    expected = expected_cursors(progress, config)
    if not isinstance(actual, dict) or set(actual) != set(expected):
        raise ValueError("persisted cursor key set is incomplete or contains unexpected keys")
    for key, expected_value in expected.items():
        value = positive_int(actual[key], f"persisted cursor {key}")
        if str(value) != expected_value:
            raise ValueError(f"persisted cursor {key} differs from controller progress")


def verify_read_only(progress: dict[str, Any], config: dict[str, Any], dsn: str) -> None:
    if not isinstance(dsn, str) or not dsn.strip():
        raise ValueError("DATABASE_URL is required")
    expected = expected_cursors(progress, config)
    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError("psycopg is required") from exc

    try:
        with psycopg.connect(
            dsn,
            connect_timeout=10,
            options="-c default_transaction_read_only=on",
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION READ ONLY")
                cursor.execute(
                    "SELECT key, value FROM meta WHERE key = ANY(%s)",
                    (list(expected.keys()),),
                )
                actual = {str(key): value for key, value in cursor.fetchall()}
    except Exception as exc:
        raise RuntimeError(
            f"read-only cursor parity query failed ({type(exc).__name__})"
        ) from exc
    validate_rows(progress, config, actual)


def self_test() -> None:
    config = {
        "worker_count": 10,
        "migration_from_count": 5,
        "cursor_namespace": "census_enrich_cursor_v2",
        "migration_from_namespace": "census_enrich_cursor",
    }
    old_workers = {
        str(index): {
            "cursor_start": 1000 + index,
            "cursor_end": 1100 + index,
            "summary": (
                f"cursor {1000 + index}->{1100 + index} "
                f"[mode=cursor shard={index}/5]"
            ),
        }
        for index in range(5)
    }
    old_progress = {
        "status": "running",
        "last_run_id": 12345,
        "latest_workers": old_workers,
    }
    old_rows = {
        f"census_enrich_cursor_{index}": str(1100 + index)
        for index in range(5)
    }
    validate_rows(old_progress, config, old_rows)

    invalid_rows = [
        {**old_rows, "census_enrich_cursor_4": "0"},
        {**old_rows, "census_enrich_cursor_4": "999999"},
        {key: value for key, value in old_rows.items() if key != "census_enrich_cursor_4"},
    ]
    for sample in invalid_rows:
        try:
            validate_rows(old_progress, config, sample)
        except ValueError:
            pass
        else:
            raise AssertionError("missing or mismatched DB cursor must fail closed")

    migrated = {
        "status": "running",
        "worker_count": 10,
        "cursor_namespace": "census_enrich_cursor_v2",
        "last_run_id": 12345,
        "partition_migration": {
            "from_worker_count": 5,
            "to_worker_count": 10,
            "from_namespace": "census_enrich_cursor",
            "to_namespace": "census_enrich_cursor_v2",
        },
        "latest_workers": {},
        "previous_latest_workers": old_workers,
    }
    validate_rows(migrated, config, old_rows)

    target_workers = {
        str(index): {
            "cursor_start": 2000 + index,
            "cursor_end": 2100 + index,
            "summary": (
                f"cursor {2000 + index}->{2100 + index} "
                f"[mode=cursor shard={index}/10]"
            ),
        }
        for index in range(10)
    }
    migrated["latest_workers"] = target_workers
    target_rows = {
        f"census_enrich_cursor_v2_{index}": str(2100 + index)
        for index in range(10)
    }
    validate_rows(migrated, config, target_rows)

    bad_progress = json.loads(json.dumps(old_progress))
    bad_progress["latest_workers"]["2"]["summary"] = "wrong partition"
    try:
        expected_cursors(bad_progress, config)
    except ValueError:
        pass
    else:
        raise AssertionError("wrong worker partition summary must fail closed")
    print("read-only cursor parity self-test passed")


    # Ten-to-twenty refinement parity: the ten source keys remain valid until
    # all twenty destination cursors are created on the first target run.
    config20 = {
        "worker_count": 20,
        "migration_from_count": 10,
        "cursor_namespace": "census_enrich_cursor_v3",
        "migration_from_namespace": "census_enrich_cursor_v2",
    }
    ten_workers = {
        str(index): {
            "cursor_start": 800000 + index,
            "cursor_end": 800100 + index,
            "summary": (
                f"cursor {800000 + index}->{800100 + index} "
                f"[mode=cursor shard={index}/10]"
            ),
        }
        for index in range(10)
    }
    ten_progress = {
        "status": "running",
        "worker_count": 10,
        "cursor_namespace": "census_enrich_cursor_v2",
        "last_run_id": 23456,
        "latest_workers": ten_workers,
    }
    ten_rows = {
        f"census_enrich_cursor_v2_{index}": str(800100 + index)
        for index in range(10)
    }
    validate_rows(ten_progress, config20, ten_rows)

    target_progress = {
        "status": "running",
        "worker_count": 20,
        "cursor_namespace": "census_enrich_cursor_v3",
        "last_run_id": 23456,
        "partition_migration": {
            "from_worker_count": 10,
            "to_worker_count": 20,
            "from_namespace": "census_enrich_cursor_v2",
            "to_namespace": "census_enrich_cursor_v3",
        },
        "latest_workers": {},
        "previous_latest_workers": ten_workers,
    }
    validate_rows(target_progress, config20, ten_rows)
    twenty_workers = {
        str(index): {
            "cursor_start": 900000 + index,
            "cursor_end": 900100 + index,
            "summary": (
                f"cursor {900000 + index}->{900100 + index} "
                f"[mode=cursor shard={index}/20]"
            ),
        }
        for index in range(20)
    }
    target_progress["latest_workers"] = twenty_workers
    twenty_rows = {
        f"census_enrich_cursor_v3_{index}": str(900100 + index)
        for index in range(20)
    }
    validate_rows(target_progress, config20, twenty_rows)

    invalid_target = dict(twenty_rows)
    invalid_target.pop("census_enrich_cursor_v3_19")
    try:
        validate_rows(target_progress, config20, invalid_target)
    except ValueError:
        pass
    else:
        raise AssertionError("missing twentieth cursor must fail closed")

    invalid_summary = json.loads(json.dumps(target_progress))
    invalid_summary["latest_workers"]["19"]["summary"] = "wrong shard marker"
    try:
        expected_cursors(invalid_summary, config20)
    except ValueError:
        pass
    else:
        raise AssertionError("incorrect two-digit worker marker must fail closed")
    print("ten-to-twenty cursor parity self-test passed")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--verify", nargs=2, metavar=("CONFIG_JSON", "PROGRESS_JSON"))
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.verify:
        config_path, progress_path = map(Path, args.verify)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        progress = json.loads(progress_path.read_text(encoding="utf-8"))
        verify_read_only(progress, config, os.environ.get("DATABASE_URL", ""))
        print(
            "read-only parity verified for "
            + str(progress.get("worker_count", config.get("migration_from_count")))
            + " current partition cursors; run_id="
            + str(progress.get("last_run_id"))
        )
        return 0
    parser.error("choose --self-test or --verify")
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"cursor parity verification failed closed: {exc}", file=sys.stderr)
        raise SystemExit(1)
