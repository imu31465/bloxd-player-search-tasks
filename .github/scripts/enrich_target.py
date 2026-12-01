"""Validation and guarded phase transitions for Player Search enrichment watermarks."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

WORKER_IDS = tuple(str(index) for index in range(10))


def _parse_timestamp(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty ISO-8601 timestamp")
    text = value.strip()
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat()


def load_target_config(path: str | Path = "ENRICH_TARGET.json") -> dict[str, Any]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("schema_version") != 1:
        raise ValueError("ENRICH_TARGET.json must use schema_version 1")

    mode = raw.get("mode")
    if mode not in {"initial_fixed", "maintenance"}:
        raise ValueError("ENRICH_TARGET.json mode must be initial_fixed or maintenance")

    try:
        target_max_id = int(raw["initial_target_max_id"])
        census_run_id = int(raw["source_census_run_id"])
        census_run_number = int(raw["source_census_run_number"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("ENRICH_TARGET.json is missing valid watermark/Census identifiers") from exc

    if target_max_id < 1 or census_run_id < 1 or census_run_number < 1:
        raise ValueError("watermark and Census identifiers must be positive integers")

    finalized_at = _parse_timestamp(raw.get("source_census_finalized_at"), "source_census_finalized_at")
    normalized: dict[str, Any] = {
        "schema_version": 1,
        "mode": mode,
        "initial_target_max_id": target_max_id,
        "source_census_run_id": census_run_id,
        "source_census_run_number": census_run_number,
        "source_census_finalized_at": finalized_at,
        "maintenance_authorized_at": None,
    }

    authorization = raw.get("maintenance_authorized_at")
    if mode == "maintenance":
        normalized["maintenance_authorized_at"] = _parse_timestamp(
            authorization, "maintenance_authorized_at"
        )
    elif authorization not in (None, ""):
        normalized["maintenance_authorized_at"] = _parse_timestamp(
            authorization, "maintenance_authorized_at"
        )

    return normalized


def transition_to_maintenance(
    progress: dict[str, Any],
    target: dict[str, Any],
    *,
    now: str | None = None,
) -> bool:
    """Enter rolling maintenance only after explicit final-verification authorization."""
    if target["mode"] != "maintenance":
        return False
    if progress.get("enrich_mode") == "maintenance":
        return False
    if not target.get("maintenance_authorized_at"):
        raise ValueError("maintenance mode requires maintenance_authorized_at")

    if progress.get("status") != "final_verification_required":
        raise ValueError("maintenance cannot start before initial full-pass final verification")
    if set(progress.get("completed_shards", [])) != set(range(10)):
        raise ValueError("maintenance transition requires all ten initial worker cycles complete")

    latest = progress.get("latest_workers")
    cycles = progress.get("worker_cycles")
    if not isinstance(latest, dict) or not isinstance(cycles, dict):
        raise ValueError("maintenance transition requires worker and cycle checkpoints")

    next_cycles: dict[str, dict[str, Any]] = {}
    for worker_id in WORKER_IDS:
        worker = latest.get(worker_id)
        cycle = cycles.get(worker_id)
        if not isinstance(worker, dict) or not isinstance(cycle, dict):
            raise ValueError(f"maintenance transition is missing worker {worker_id}")
        if any(int(worker.get(key, 0) or 0) != 0 for key in ("err", "probe429", "pending")):
            raise ValueError(f"maintenance transition has unresolved outcomes for worker {worker_id}")
        if cycle.get("completed") is not True or cycle.get("wrapped") is not True:
            raise ValueError(f"maintenance transition has incomplete initial cycle for worker {worker_id}")
        cursor = int(worker.get("cursor_end") or 0)
        if cursor < 1:
            raise ValueError(f"maintenance transition has invalid cursor for worker {worker_id}")
        next_cycles[worker_id] = {
            "start_cursor": cursor,
            "wrapped": False,
            "completed": False,
        }

    progress["worker_cycles"] = next_cycles
    progress["completed_shards"] = []
    progress["enrich_mode"] = "maintenance"
    progress["maintenance_authorized_at"] = target["maintenance_authorized_at"]
    progress["maintenance_started_at"] = now or datetime.now(timezone.utc).isoformat()
    progress["status"] = "running"
    progress["last_pause_reason"] = None
    progress.pop("final_verification_required_at", None)
    progress.pop("completed_at", None)
    return True


def bind_target_to_progress(
    progress: dict[str, Any],
    target: dict[str, Any],
    *,
    now: str | None = None,
) -> bool:
    """Bind the immutable initial watermark and optionally perform the gated transition."""
    stored = progress.get("initial_target_max_id")
    if stored is not None and int(stored) != target["initial_target_max_id"]:
        raise ValueError(
            "ENRICH_TARGET.json attempted to change the immutable initial_target_max_id"
        )

    source_run = progress.get("initial_target_source_census_run_id")
    if source_run is not None and int(source_run) != target["source_census_run_id"]:
        raise ValueError("initial target Census source cannot be changed")

    progress["initial_target_max_id"] = target["initial_target_max_id"]
    progress["initial_target_source_census_run_id"] = target["source_census_run_id"]
    progress["initial_target_source_census_run_number"] = target["source_census_run_number"]
    progress["initial_target_source_census_finalized_at"] = target["source_census_finalized_at"]

    if target["mode"] == "initial_fixed":
        if progress.get("enrich_mode") == "maintenance":
            raise ValueError("maintenance mode cannot be reverted to the initial fixed generation")
        progress["enrich_mode"] = "initial_fixed"
        return False

    return transition_to_maintenance(progress, target, now=now)


def _self_test() -> None:
    fixed = {
        "mode": "initial_fixed",
        "initial_target_max_id": 5_255_705,
        "source_census_run_id": 46679499575,
        "source_census_run_number": 74,
        "source_census_finalized_at": "2026-12-01T15:39:40+00:00",
        "maintenance_authorized_at": None,
    }
    progress: dict[str, Any] = {"status": "running"}
    bind_target_to_progress(progress, fixed)
    assert progress["initial_target_max_id"] == 5_255_705
    changed_target = dict(fixed, initial_target_max_id=5_300_000)
    try:
        bind_target_to_progress(progress, changed_target)
    except ValueError:
        pass
    else:
        raise AssertionError("mutable initial watermark was accepted")

    ready = {
        "status": "final_verification_required",
        "completed_shards": list(range(10)),
        "latest_workers": {
            str(i): {"cursor_end": 250_000 + i, "err": 0, "probe429": 0, "pending": 0}
            for i in range(10)
        },
        "worker_cycles": {
            str(i): {"start_cursor": 242_336, "wrapped": True, "completed": True}
            for i in range(10)
        },
    }
    maintenance = dict(fixed, mode="maintenance", maintenance_authorized_at="2026-12-03T00:00:00Z")
    assert bind_target_to_progress(ready, maintenance, now="2026-12-03T00:01:00+00:00")
    assert ready["status"] == "running"
    assert ready["enrich_mode"] == "maintenance"
    assert ready["completed_shards"] == []
    assert all(not cycle["completed"] and not cycle["wrapped"] for cycle in ready["worker_cycles"].values())

    incomplete = dict(ready)
    incomplete["status"] = "running"
    incomplete["enrich_mode"] = "initial_fixed"
    try:
        transition_to_maintenance(incomplete, maintenance)
    except ValueError:
        pass
    else:
        raise AssertionError("maintenance started without final-verification gate")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _self_test()
        print("enrichment target self-test passed")
