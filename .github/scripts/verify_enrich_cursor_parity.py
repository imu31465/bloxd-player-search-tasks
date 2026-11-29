#!/usr/bin/env python3
"""Read-only parity check between controller progress and legacy Neon cursors."""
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


def expected_cursors(progress: dict[str, Any], config: dict[str, Any]) -> dict[str, str]:
    count = positive_int(config.get("migration_from_count"), "migration_from_count")
    namespace = config.get("migration_from_namespace")
    if not isinstance(namespace, str) or not re.fullmatch(r"[A-Za-z0-9_]{1,80}", namespace):
        raise ValueError("migration_from_namespace is invalid")
    if progress.get("status") != "running":
        raise ValueError("cursor parity requires running progress")
    if positive_int(progress.get("worker_count", count), "worker_count") != count:
        raise ValueError("progress worker count differs from source partition count")
    if progress.get("cursor_namespace", namespace) != namespace:
        raise ValueError("progress cursor namespace differs from source namespace")
    positive_int(progress.get("last_run_id"), "last_run_id")

    workers = progress.get("latest_workers")
    keys = {str(index) for index in range(count)}
    if not isinstance(workers, dict) or set(workers) != keys:
        raise ValueError("latest_workers must contain exactly the legacy partition set")

    expected: dict[str, str] = {}
    for index in range(count):
        state = workers[str(index)]
        if not isinstance(state, dict):
            raise ValueError(f"latest worker {index} state is invalid")
        start = positive_int(state.get("cursor_start"), f"worker {index} cursor_start")
        end = positive_int(state.get("cursor_end"), f"worker {index} cursor_end")
        summary = state.get("summary")
        if not isinstance(summary, str):
            raise ValueError(f"latest worker {index} summary is missing")
        if f"[mode=cursor shard={index}/{count}]" not in summary:
            raise ValueError(f"latest worker {index} summary has the wrong partition marker")
        match = re.search(r"cursor\s+(\d+)->(\d+)", summary)
        if match is None or int(match.group(1)) != start or int(match.group(2)) != end:
            raise ValueError(f"latest worker {index} summary cursor differs from progress")
        expected[f"{namespace}_{index}"] = str(end)
    return expected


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
        "migration_from_count": 5,
        "migration_from_namespace": "census_enrich_cursor",
    }
    progress = {
        "status": "running",
        "worker_count": 5,
        "cursor_namespace": "census_enrich_cursor",
        "last_run_id": 12345,
        "latest_workers": {
            str(index): {
                "cursor_start": 1000 + index,
                "cursor_end": 1100 + index,
                "summary": (
                    f"cursor {1000 + index}->{1100 + index} "
                    f"[mode=cursor shard={index}/5]"
                ),
            }
            for index in range(5)
        },
    }
    rows = {
        f"census_enrich_cursor_{index}": str(1100 + index)
        for index in range(5)
    }
    validate_rows(progress, config, rows)

    invalid_rows = [
        {**rows, "census_enrich_cursor_4": "0"},
        {**rows, "census_enrich_cursor_4": "999999"},
        {key: value for key, value in rows.items() if key != "census_enrich_cursor_4"},
    ]
    for sample in invalid_rows:
        try:
            validate_rows(progress, config, sample)
        except ValueError:
            pass
        else:
            raise AssertionError("missing or mismatched DB cursor must fail closed")

    bad_progress = json.loads(json.dumps(progress))
    bad_progress["latest_workers"]["2"]["summary"] = "wrong partition"
    try:
        expected_cursors(bad_progress, config)
    except ValueError:
        pass
    else:
        raise AssertionError("wrong worker partition summary must fail closed")
    print("read-only cursor parity self-test passed")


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
            + str(config.get("migration_from_count"))
            + " legacy cursors; run_id="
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
