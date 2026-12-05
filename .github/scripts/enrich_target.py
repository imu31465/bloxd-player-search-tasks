"""Validation and guarded phase transitions for Player Search enrichment watermarks."""
from __future__ import annotations

import json
import re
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
    transition_policy = raw.get("maintenance_transition_policy", "verified_only")
    if transition_policy not in {"verified_only", "after_run_commit"}:
        raise ValueError("maintenance_transition_policy is invalid")

    maintenance_after_run_id = None
    maintenance_overlap_run_id = None
    if transition_policy == "after_run_commit":
        if mode != "maintenance":
            raise ValueError("after_run_commit policy is valid only in maintenance mode")
        try:
            maintenance_after_run_id = int(raw["maintenance_after_run_id"])
            maintenance_overlap_run_id = int(raw["maintenance_overlap_run_id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(
                "after_run_commit requires maintenance_after_run_id and maintenance_overlap_run_id"
            ) from exc
        if maintenance_after_run_id < 1 or maintenance_overlap_run_id <= maintenance_after_run_id:
            raise ValueError("maintenance run IDs must be positive and overlap must follow activation")

    normalized: dict[str, Any] = {
        "schema_version": 1,
        "mode": mode,
        "initial_target_max_id": target_max_id,
        "source_census_run_id": census_run_id,
        "source_census_run_number": census_run_number,
        "source_census_finalized_at": finalized_at,
        "maintenance_authorized_at": None,
        "maintenance_transition_policy": transition_policy,
        "maintenance_after_run_id": maintenance_after_run_id,
        "maintenance_overlap_run_id": maintenance_overlap_run_id,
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
    """Enter rolling maintenance after verification or an explicit safe handoff."""
    if target["mode"] != "maintenance":
        return False
    if progress.get("enrich_mode") == "maintenance":
        return False
    if not target.get("maintenance_authorized_at"):
        raise ValueError("maintenance mode requires maintenance_authorized_at")

    policy = target.get("maintenance_transition_policy", "verified_only")
    early_handoff = False
    if policy == "after_run_commit":
        activation_run_id = int(target["maintenance_after_run_id"])
        if (
            progress.get("status") == "running"
            and int(progress.get("last_run_id") or 0) >= activation_run_id
        ):
            early_handoff = True
        elif progress.get("status") == "running":
            # The specifically authorized checkpoint has not been recorded yet.
            # Keep processing with the existing fixed watermark until it is.
            return False
        else:
            raise ValueError("early maintenance handoff requires a running cursor chain")
    elif policy != "verified_only":
        raise ValueError("unsupported maintenance transition policy")

    verified_handoff = (
        progress.get("status") == "final_verification_required"
        and set(progress.get("completed_shards", [])) == set(range(10))
    )
    if not early_handoff and not verified_handoff:
        raise ValueError("maintenance requires final verification or an explicit after-run handoff")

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

        err = int(worker.get("err", 0) or 0)
        probe429 = int(worker.get("probe429", 0) or 0)
        pending = int(worker.get("pending", 0) or 0)
        retry_count = int(worker.get("retry_count", 0) or 0)
        abort_reason = worker.get("abort_reason")
        if early_handoff:
            # A transient error is safe only when the worker retained it in
            # the pending cursor and the controller's bounded retry budget
            # has not been exhausted. Never hand off a 429 storm.
            resumable_stop = (
                abort_reason is None
                or re.fullmatch(r"fetch cap [0-9]+ reached", str(abort_reason))
            )
            if probe429:
                raise ValueError(
                    f"maintenance transition has unresolved probe 429s for worker {worker_id}"
                )
            if pending and not resumable_stop:
                raise ValueError(
                    f"maintenance transition has non-resumable pending work for worker {worker_id}"
                )
            if err and not (pending and resumable_stop and retry_count <= 3):
                raise ValueError(
                    f"maintenance transition has non-resumable fetch errors for worker {worker_id}"
                )
        else:
            if err or probe429 or pending:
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
    if early_handoff:
        progress["maintenance_transition_kind"] = "operator-authorized-cursor-preserving-handoff"
        progress["maintenance_activation_run_id"] = int(target["maintenance_after_run_id"])
        progress["maintenance_overlap_run_id"] = int(target["maintenance_overlap_run_id"])
    else:
        progress["maintenance_transition_kind"] = "verified-initial-pass"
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

    early_progress = {
        "status": "running",
        "last_run_id": 901,
        "enrich_mode": "initial_fixed",
        "initial_target_max_id": 5_255_705,
        "initial_target_source_census_run_id": 46679499575,
        "worker_cycles": {
            str(i): {"start_cursor": 242336, "wrapped": False, "completed": False}
            for i in range(10)
        },
        "latest_workers": {
            str(i): {
                "cursor_end": 3_200_000 + i,
                "err": 0,
                "probe429": 0,
                "pending": 600,
                "abort_reason": "fetch cap 400 reached",
            }
            for i in range(10)
        },
    }
    early_target = dict(
        fixed,
        mode="maintenance",
        maintenance_authorized_at="2026-12-05T17:00:00Z",
        maintenance_transition_policy="after_run_commit",
        maintenance_after_run_id=902,
        maintenance_overlap_run_id=903,
    )
    assert bind_target_to_progress(early_progress, early_target) is False
    assert early_progress["enrich_mode"] == "initial_fixed"
    early_progress["last_run_id"] = 902
    assert bind_target_to_progress(
        early_progress, early_target, now="2026-12-05T17:08:00+00:00"
    ) is True
    assert early_progress["enrich_mode"] == "maintenance"
    assert early_progress["maintenance_activation_run_id"] == 902
    assert early_progress["worker_cycles"]["0"]["start_cursor"] == 3_200_000
    assert early_progress["worker_cycles"]["0"]["completed"] is False

    retryable_progress = {
        "status": "running",
        "last_run_id": 902,
        "enrich_mode": "initial_fixed",
        "initial_target_max_id": 5_255_705,
        "initial_target_source_census_run_id": 46679499575,
        "worker_cycles": {
            str(i): {"start_cursor": 242336, "wrapped": False, "completed": False}
            for i in range(10)
        },
        "latest_workers": {
            str(i): {
                "cursor_end": 3_210_000 + i,
                "err": 1 if i in (0, 6) else 0,
                "probe429": 0,
                "pending": 600,
                "abort_reason": "fetch cap 400 reached",
                "retry_count": 1 if i in (0, 6) else 0,
            }
            for i in range(10)
        },
    }
    assert bind_target_to_progress(
        retryable_progress, early_target, now="2026-12-05T17:09:00+00:00"
    ) is True

    unsafe_progress = {
        "status": "running",
        "last_run_id": 902,
        "enrich_mode": "initial_fixed",
        "initial_target_max_id": 5_255_705,
        "initial_target_source_census_run_id": 46679499575,
        "worker_cycles": {
            str(i): {"start_cursor": 242336, "wrapped": False, "completed": False}
            for i in range(10)
        },
        "latest_workers": {
            str(i): {
                "cursor_end": 3_210_000 + i,
                "err": 1 if i == 4 else 0,
                "probe429": 0,
                "pending": 0,
                "abort_reason": None,
                "retry_count": 4 if i == 4 else 0,
            }
            for i in range(10)
        },
    }
    try:
        bind_target_to_progress(unsafe_progress, early_target)
    except ValueError:
        pass
    else:
        raise AssertionError("early maintenance accepted an error outside the retry cursor")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _self_test()
        print("enrichment target self-test passed")
