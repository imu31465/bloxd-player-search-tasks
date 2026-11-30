#!/usr/bin/env python3
"""Safely migrate controller progress for a modulo partition refinement.

The matching database cursors are inherited by the private source worker from
the old cursor namespace. This script changes controller metadata only; it
never reads or writes Neon and never changes a cursor value.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


_NAMESPACE_RE = re.compile(r"^[A-Za-z0-9_]{1,80}$")


def _namespace(value: Any, name: str) -> str:
    if not isinstance(value, str) or not _NAMESPACE_RE.fullmatch(value):
        raise ValueError(f"{name} must be 1-80 ASCII letters, digits, or underscores")
    return value


def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a positive integer")
    try:
        result = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a positive integer") from exc
    if result < 1:
        raise ValueError(f"{name} must be a positive integer")
    return result


def migrate_progress(progress: dict[str, Any], config: dict[str, Any]) -> bool:
    """Refine worker_cycles and completed_shards; return True when changed."""
    target_count = _positive_int(config.get("worker_count"), "worker_count")
    source_count = _positive_int(config.get("migration_from_count"), "migration_from_count")
    target_namespace = _namespace(config.get("cursor_namespace"), "cursor_namespace")
    source_namespace = _namespace(
        config.get("migration_from_namespace"),
        "migration_from_namespace",
    )
    if target_namespace == source_namespace:
        raise ValueError("cursor migration requires a new namespace")
    if target_count <= source_count or target_count % source_count:
        raise ValueError("target worker_count must be a strict integer multiple of source count")
    if progress.get("status") != "running":
        raise ValueError("only a running full-pass state may be partition-migrated")

    current_count = _positive_int(
        progress.get("worker_count", source_count),
        "current worker_count",
    )
    current_namespace = progress.get("cursor_namespace", source_namespace)
    if current_count == target_count:
        if current_namespace != target_namespace:
            raise ValueError("worker_count already matches but cursor namespace does not")
        target_cycles = progress.get("worker_cycles")
        expected_target_keys = {str(index) for index in range(target_count)}
        if not isinstance(target_cycles, dict) or set(target_cycles) != expected_target_keys:
            raise ValueError("target worker_cycles keys do not match the migrated worker count")
        for target_index in range(target_count):
            cycle = target_cycles[str(target_index)]
            if not isinstance(cycle, dict):
                raise ValueError(f"target worker cycle {target_index} is invalid")
            start_cursor = cycle.get("start_cursor")
            if isinstance(start_cursor, bool) or not isinstance(start_cursor, int) or start_cursor < 1:
                raise ValueError(f"target worker cycle {target_index} has an invalid start_cursor")
            if not isinstance(cycle.get("wrapped"), bool) or not isinstance(cycle.get("completed"), bool):
                raise ValueError(f"target worker cycle {target_index} has invalid completion flags")
        target_completed = progress.get("completed_shards", [])
        if not isinstance(target_completed, list) or any(
            isinstance(index, bool)
            or not isinstance(index, int)
            or index < 0
            or index >= target_count
            for index in target_completed
        ) or len(set(target_completed)) != len(target_completed):
            raise ValueError("target completed_shards does not match the target worker count")
        completed_from_cycles = {
            index for index in range(target_count)
            if target_cycles[str(index)].get("completed") is True
        }
        if set(target_completed) != completed_from_cycles:
            raise ValueError("target completed_shards and worker_cycles are inconsistent")
        return False
    if current_count != source_count or current_namespace != source_namespace:
        raise ValueError(
            "progress worker count/namespace does not match the declared migration source"
        )

    old_cycles = progress.get("worker_cycles")
    if not isinstance(old_cycles, dict):
        raise ValueError("worker_cycles must be an object")
    expected_cycle_keys = {str(index) for index in range(source_count)}
    if set(old_cycles) != expected_cycle_keys:
        raise ValueError("worker_cycles keys do not exactly match the source worker count")
    for source_index in range(source_count):
        cycle = old_cycles.get(str(source_index))
        if not isinstance(cycle, dict):
            raise ValueError(f"source worker cycle {source_index} is missing")
        start_cursor = cycle.get("start_cursor")
        if isinstance(start_cursor, bool) or not isinstance(start_cursor, int) or start_cursor < 1:
            raise ValueError(f"source worker cycle {source_index} has an invalid start_cursor")
        if not isinstance(cycle.get("wrapped"), bool) or not isinstance(cycle.get("completed"), bool):
            raise ValueError(f"source worker cycle {source_index} has invalid completion flags")

    old_completed = progress.get("completed_shards", [])
    if not isinstance(old_completed, list) or any(
        isinstance(index, bool)
        or not isinstance(index, int)
        or index < 0
        or index >= source_count
        for index in old_completed
    ) or len(set(old_completed)) != len(old_completed):
        raise ValueError("completed_shards does not match the source worker count")
    completed_source = {
        index for index in range(source_count)
        if old_cycles[str(index)].get("completed") is True
    }
    if set(old_completed) != completed_source:
        raise ValueError("completed_shards and worker_cycles completion flags are inconsistent")

    old_latest_workers = progress.get("latest_workers")
    expected_latest_keys = {str(index) for index in range(source_count)}
    if not isinstance(old_latest_workers, dict) or set(old_latest_workers) != expected_latest_keys:
        raise ValueError("latest_workers must contain exactly the source partition set")

    new_cycles: dict[str, dict[str, Any]] = {}
    new_completed: list[int] = []
    mapping: list[int] = []
    for target_index in range(target_count):
        source_index = target_index % source_count
        mapping.append(source_index)
        new_cycles[str(target_index)] = copy.deepcopy(old_cycles[str(source_index)])
        if source_index in completed_source:
            new_cycles[str(target_index)]["completed"] = True
            new_completed.append(target_index)

    progress["previous_worker_count"] = source_count
    progress["worker_count"] = target_count
    progress["cursor_namespace"] = target_namespace
    progress["worker_cycles"] = new_cycles
    progress["completed_shards"] = sorted(new_completed)
    progress["previous_latest_workers"] = copy.deepcopy(old_latest_workers)
    progress["latest_workers"] = {}
    progress["partition_migration"] = {
        "from_worker_count": source_count,
        "to_worker_count": target_count,
        "from_namespace": source_namespace,
        "to_namespace": target_namespace,
        "source_partition_for_target": mapping,
        "last_processed_run_id": progress.get("last_run_id"),
        "migrated_at": datetime.now(timezone.utc).isoformat(),
    }
    progress["last_seen_at"] = datetime.now(timezone.utc).isoformat()
    return True


def self_test() -> None:
    base = {
        "status": "running",
        "worker_cycles": {
            str(index): {
                "start_cursor": 242336,
                "wrapped": index in {2, 4},
                "completed": index == 4,
            }
            for index in range(5)
        },
        "completed_shards": [4],
        "last_run_id": 12345,
        "latest_workers": {
            str(index): {
                "cursor_start": 870000 + index,
                "cursor_end": 870100 + index,
                "summary": (
                    f"cursor {870000 + index}->{870100 + index} "
                    f"[mode=cursor shard={index}/5]"
                ),
            }
            for index in range(5)
        },
    }
    config = {
        "worker_count": 10,
        "migration_from_count": 5,
        "cursor_namespace": "census_enrich_cursor_v2",
        "migration_from_namespace": "census_enrich_cursor",
    }
    changed = migrate_progress(base, config)
    assert changed is True
    assert base["worker_count"] == 10
    assert base["cursor_namespace"] == "census_enrich_cursor_v2"
    assert base["completed_shards"] == [4, 9]
    assert base["worker_cycles"]["0"] == base["worker_cycles"]["5"]
    assert base["worker_cycles"]["4"] == base["worker_cycles"]["9"]
    assert base["worker_cycles"]["2"]["wrapped"] is True
    assert base["latest_workers"] == {}
    assert set(base["previous_latest_workers"]) == {"0", "1", "2", "3", "4"}
    assert migrate_progress(base, config) is False
    corrupt_target = copy.deepcopy(base)
    corrupt_target["worker_cycles"].pop("9")
    try:
        migrate_progress(corrupt_target, config)
    except ValueError:
        pass
    else:
        raise AssertionError("corrupt target progress must not be accepted as migrated")
    for bad in (
        {**config, "worker_count": 8},
        {**config, "worker_count": 5},
        {**config, "cursor_namespace": "census_enrich_cursor"},
    ):
        sample = {
            "status": "running",
            "worker_cycles": {
                str(index): {"start_cursor": 242336, "wrapped": False, "completed": False}
                for index in range(5)
            },
            "completed_shards": [],
        }
        try:
            migrate_progress(sample, bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid migration config was accepted: {bad}")
    missing = {
        "status": "running",
        "worker_cycles": {},
        "completed_shards": [],
    }
    try:
        migrate_progress(missing, config)
    except ValueError:
        pass
    else:
        raise AssertionError("missing source cycles must fail closed")
    invalid_states = []
    extra_cycle = copy.deepcopy({
        "status": "running",
        "worker_cycles": {
            str(index): {"start_cursor": 242336, "wrapped": False, "completed": False}
            for index in range(5)
        },
        "completed_shards": [],
    })
    extra_cycle["worker_cycles"]["5"] = {
        "start_cursor": 242336,
        "wrapped": False,
        "completed": False,
    }
    invalid_states.append(extra_cycle)

    mismatch = {
        "status": "running",
        "worker_cycles": {
            str(index): {
                "start_cursor": 242336,
                "wrapped": index == 4,
                "completed": index == 4,
            }
            for index in range(5)
        },
        "completed_shards": [],
    }
    invalid_states.append(mismatch)

    invalid_cursor = copy.deepcopy({
        "status": "running",
        "worker_cycles": {
            str(index): {
                "start_cursor": True if index == 0 else 242336,
                "wrapped": False,
                "completed": False,
            }
            for index in range(5)
        },
        "completed_shards": [],
    })
    invalid_states.append(invalid_cursor)

    for sample in invalid_states:
        try:
            migrate_progress(sample, config)
        except ValueError:
            pass
        else:
            raise AssertionError("inconsistent or invalid source progress must fail closed")

    for bad_namespace in ("has space", "bad-name", "a" * 81):
        bad_config = {**config, "cursor_namespace": bad_namespace}
        sample = {
            "status": "running",
            "worker_cycles": {
                str(index): {"start_cursor": 242336, "wrapped": False, "completed": False}
                for index in range(5)
            },
            "completed_shards": [],
        }
        try:
            migrate_progress(sample, bad_config)
        except ValueError:
            pass
        else:
            raise AssertionError("unsafe cursor namespace must fail closed")


    # Ten-to-twenty refinement: every new even/odd child must inherit its
    # source modulo-10 cycle, without changing the existing cursor values.
    ten_cycles = {
        str(index): {
            "start_cursor": 242336,
            "wrapped": index in {2, 4, 8},
            "completed": index == 4,
        }
        for index in range(10)
    }
    ten_workers = {
        str(index): {
            "cursor_start": 900000 + index,
            "cursor_end": 900100 + index,
            "summary": (
                f"cursor {900000 + index}->{900100 + index} "
                f"[mode=cursor shard={index}/10]"
            ),
        }
        for index in range(10)
    }
    ten_state = {
        "status": "running",
        "worker_count": 10,
        "cursor_namespace": "census_enrich_cursor_v2",
        "worker_cycles": ten_cycles,
        "completed_shards": [4],
        "last_run_id": 67890,
        "latest_workers": ten_workers,
    }
    twenty_config = {
        "worker_count": 20,
        "migration_from_count": 10,
        "cursor_namespace": "census_enrich_cursor_v3",
        "migration_from_namespace": "census_enrich_cursor_v2",
    }
    assert migrate_progress(ten_state, twenty_config) is True
    assert ten_state["worker_count"] == 20
    assert ten_state["cursor_namespace"] == "census_enrich_cursor_v3"
    assert ten_state["completed_shards"] == [4, 14]
    assert ten_state["worker_cycles"]["0"] == ten_state["worker_cycles"]["10"]
    assert ten_state["worker_cycles"]["9"] == ten_state["worker_cycles"]["19"]
    assert ten_state["worker_cycles"]["4"]["completed"] is True
    assert ten_state["worker_cycles"]["14"]["completed"] is True
    assert ten_state["worker_cycles"]["2"]["wrapped"] is True
    assert ten_state["worker_cycles"]["12"]["wrapped"] is True
    assert ten_state["latest_workers"] == {}
    assert ten_state["previous_latest_workers"] == ten_workers
    assert ten_state["partition_migration"]["source_partition_for_target"] == (
        list(range(10)) + list(range(10))
    )
    assert ten_state["partition_migration"]["last_processed_run_id"] == 67890
    assert migrate_progress(ten_state, twenty_config) is False

    corrupt = copy.deepcopy(ten_state)
    corrupt["worker_cycles"].pop("19")
    try:
        migrate_progress(corrupt, twenty_config)
    except ValueError:
        pass
    else:
        raise AssertionError("missing target cycle must fail closed")

    for bad_config in (
        {**twenty_config, "worker_count": 30},
        {**twenty_config, "worker_count": 10},
        {**twenty_config, "cursor_namespace": "census_enrich_cursor_v2"},
    ):
        sample = {
            "status": "running",
            "worker_count": 10,
            "cursor_namespace": "census_enrich_cursor_v2",
            "worker_cycles": {
                str(index): {
                    "start_cursor": 242336,
                    "wrapped": False,
                    "completed": False,
                }
                for index in range(10)
            },
            "completed_shards": [],
            "last_run_id": 1,
            "latest_workers": {
                str(index): {
                    "cursor_start": 900000 + index,
                    "cursor_end": 900100 + index,
                    "summary": (
                        f"cursor {900000 + index}->{900100 + index} "
                        f"[mode=cursor shard={index}/10]"
                    ),
                }
                for index in range(10)
            },
        }
        try:
            migrate_progress(sample, bad_config)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid ten-to-twenty migration config accepted: {bad_config}")
    print("ten-to-twenty progress migration self-test passed")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--migrate", nargs=2, metavar=("CONFIG_JSON", "PROGRESS_JSON"))
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("partition progress migration self-test passed")
        return 0
    if args.migrate:
        config_path, progress_path = map(Path, args.migrate)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        progress = json.loads(progress_path.read_text(encoding="utf-8"))
        changed = migrate_progress(progress, config)
        if changed:
            progress_path.write_text(
                json.dumps(progress, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        print("changed=" + str(changed).lower())
        print("worker_count=" + str(progress.get("worker_count")))
        print("cursor_namespace=" + str(progress.get("cursor_namespace")))
        return 0
    parser.error("choose --self-test or --migrate")
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"partition progress migration failed closed: {exc}", file=sys.stderr)
        raise SystemExit(1)
