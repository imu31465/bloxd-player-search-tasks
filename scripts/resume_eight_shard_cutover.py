#!/usr/bin/env python3
"""Cursor-preserving, fail-closed activation after exact Neon 8-shard verification.

This script must only run from neon-shard-migration.yml after a fresh verify
operation and after checking that all writers/controllers are idle. It changes
the paused/running state and CUTOVER gate, never cursor values or worker cycles.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SHARDS = tuple(f"shard-{index:02d}" for index in range(1, 9))
PLAYER_TABLES = ("players", "player_snapshots")
JOURNAL_SHARDS = SHARDS[1:]


def canonical_hash(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def verify_report(path: Path) -> dict[str, Any]:
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("source_rows_retained") is not True or report.get("target_deletions") != 0:
        raise SystemExit("Verification report does not prove additive, source-preserving migration.")
    exact = report.get("exact_verification")
    if not isinstance(exact, dict):
        raise SystemExit("Missing exact_verification in the eight-shard verification report.")

    expected = {
        f"{shard}/{table}"
        for shard in SHARDS
        for table in PLAYER_TABLES
    }
    expected.add("shard-01/meta")
    expected.update(f"{shard}/player_fetch_attempts" for shard in JOURNAL_SHARDS)
    if set(exact) != expected:
        missing = sorted(expected - set(exact))
        extra = sorted(set(exact) - expected)
        raise SystemExit(
            "Eight-shard verification key set is incomplete "
            f"(missing={len(missing)}, unexpected={len(extra)})."
        )

    counts: dict[str, int] = {}
    for key, value in exact.items():
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SystemExit(f"Invalid verified row count for {key}.")
        counts[key] = value
    for shard in SHARDS:
        if counts[f"{shard}/players"] <= 0 or counts[f"{shard}/player_snapshots"] <= 0:
            raise SystemExit(f"Verified player or snapshot data is missing from {shard}.")
    if counts["shard-01/meta"] < 1:
        raise SystemExit("Control-plane Meta rows were not verified on shard-01.")
    if sum(counts[f"{shard}/player_fetch_attempts"] for shard in JOURNAL_SHARDS) <= 0:
        raise SystemExit("No fetch-attempt journal rows were verified across shard-02..08.")

    return {"counts": counts, "players": sum(counts[f"{s}/players"] for s in SHARDS),
            "snapshots": sum(counts[f"{s}/player_snapshots"] for s in SHARDS),
            "attempts": sum(counts[f"{s}/player_fetch_attempts"] for s in JOURNAL_SHARDS),
            "meta": counts["shard-01/meta"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verification_report", type=Path)
    args = parser.parse_args()

    summary = verify_report(args.verification_report)
    root = Path.cwd()
    cutover_path = root / "CUTOVER.json"
    progress_path = root / "ENRICH_PROGRESS.json"
    readme_path = root / "README.md"

    cutover = json.loads(cutover_path.read_text(encoding="utf-8"))
    progress = json.loads(progress_path.read_text(encoding="utf-8"))
    if cutover.get("enabled") is not False:
        raise SystemExit("Refusing activation: CUTOVER.json must still be disabled.")
    pause_reason = str(cutover.get("pause_reason") or "")
    if not pause_reason.startswith("free-tier-1GiB-shard-capacity-blocks-enrich-and-census-writes"):
        raise SystemExit("Refusing activation: CUTOVER pause reason is not the reviewed free-tier capacity blocker.")
    if progress.get("status") != "paused":
        raise SystemExit("Refusing activation: ENRICH_PROGRESS.json must still be paused.")
    if progress.get("last_pause_reason") != "consecutive-enrich-workflow-failures":
        raise SystemExit("Refusing activation: enrichment pause reason does not match the capacity recovery.")
    if progress.get("enrich_mode") != "maintenance":
        raise SystemExit("Refusing activation: full-profile maintenance mode is not active.")

    worker_cycles = progress.get("worker_cycles")
    latest_workers = progress.get("latest_workers")
    if not isinstance(worker_cycles, dict) or set(worker_cycles) != {str(i) for i in range(10)}:
        raise SystemExit("Refusing activation: expected all ten existing enrichment worker cycles.")
    if not isinstance(latest_workers, dict) or set(latest_workers) != {str(i) for i in range(10)}:
        raise SystemExit("Refusing activation: expected all ten existing worker summaries.")

    # These fields are authoritative progress/cursor evidence and are never
    # assigned or reconstructed by this recovery script.
    cursor_fields = (
        "worker_cycles", "latest_workers", "completed_shards",
        "last_run_id", "total_runs_observed", "initial_target_max_id",
        "initial_target_source_census_run_id", "initial_target_source_census_run_number",
        "initial_target_source_census_finalized_at", "latest_live_max_id",
        "enrich_mode", "maintenance_transition_kind",
    )
    cursor_hash_before = canonical_hash({key: progress.get(key) for key in cursor_fields})
    original_progress = copy.deepcopy(progress)
    now = datetime.now(timezone.utc).isoformat()

    # Restrict differences to state/operational metadata only. No cursor,
    # worker summary, retry cursor, watermark, or run accounting is rewritten.
    progress["status"] = "running"
    progress["last_pause_reason"] = None
    progress["last_seen_at"] = now
    progress.pop("consecutive_workflow_failures", None)
    progress.pop("last_failed_run", None)
    progress["last_recovery"] = {
        "at": now,
        "reason": "verified-free-neon-eight-shard-rebalance",
        "shard_count": 8,
        "virtual_bucket_count": 64,
        "verified_player_rows": summary["players"],
        "verified_snapshot_rows": summary["snapshots"],
        "verified_attempt_rows": summary["attempts"],
        "verified_control_meta_rows": summary["meta"],
        "source_rows_retained": True,
        "cursors_reset": False,
        "worker_count": 10,
        "cursor_fields_sha256_before": cursor_hash_before,
    }
    previous_note = str(progress.get("note") or "")
    progress["note"] = (
        "2026-12-11 Free Neon capacity recovery: eight independent Free projects "
        "now own the stable 64-bucket map (eight buckets per project). Player and "
        "snapshot rows, all control Meta/cursor rows, and the seven-way fetch "
        "journal were exactly verified against the four unchanged source projects. "
        "The ten v2 worker summaries, retry state and cursor cycles were preserved "
        "without reset. Production writers are resumed; the full-profile pass "
        "remains incomplete and must continue through its normal wrap/reconciliation "
        "acceptance checks.\n\n" + previous_note
    )

    after_hash = canonical_hash({key: progress.get(key) for key in cursor_fields})
    if after_hash != cursor_hash_before:
        raise SystemExit("Cursor-preservation assertion failed; refusing writer activation.")

    # All non-approved fields must still be identical to the original progress
    # document. This guards against accidentally resetting hidden controller state.
    allowed = {
        "status", "last_pause_reason", "last_seen_at",
        "consecutive_workflow_failures", "last_failed_run", "last_recovery", "note",
    }
    for key in set(original_progress) | set(progress):
        if key not in allowed and original_progress.get(key) != progress.get(key):
            raise SystemExit(f"Unexpected ENRICH_PROGRESS change outside recovery metadata: {key}")

    cutover["enabled"] = True
    cutover["last_paused_at"] = cutover.get("paused_at") or cutover.get("last_paused_at")
    cutover.pop("paused_at", None)
    cutover["resumed_at"] = now
    cutover["last_resume_reason"] = "verified-free-neon-eight-shard-rebalance"
    cutover.pop("pause_reason", None)
    cutover["note"] = (
        "Production Census and Enrich writers re-enabled after an additive, exact "
        "value-verified Free Neon eight-shard rebalance. The 64 virtual buckets are "
        "unchanged; shard-01 retains control Meta/cursors and shards 02–08 share the "
        "fetch-attempt journal. All ten v2 cursor cycles, worker summaries and retry "
        "state were preserved. The full-profile refresh remains incomplete."
    )

    progress_path.write_text(
        json.dumps(progress, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    cutover_path.write_text(
        json.dumps(cutover, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    readme = readme_path.read_text(encoding="utf-8")
    heading = "## 2026-12-11 Free Neon eight-shard capacity recovery"
    if heading not in readme:
        section = (
            heading + "\n\n"
            f"- The production writer topology now uses eight independent Free Neon "
            f"projects behind the same 64 virtual buckets. Exact verified contents: "
            f"**{summary['players']:,} players, {summary['snapshots']:,} snapshots, "
            f"{summary['attempts']:,} fetch-attempt journal rows, and "
            f"{summary['meta']:,} control Meta rows**.\n"
            "- The four old source projects and all source rows remain retained. "
            "No player or snapshot rows were deleted, and no Neon paid plan, compute "
            "upgrade, or billing change was made.\n"
            "- The writer gate was enabled only after an independent exact-value "
            "verification of every player, snapshot, Meta, and journal row. The "
            "ten v2 cursor cycles, worker summaries, retries, and run accounting "
            "were preserved; no cursor was reset.\n"
            "- Census and the continuation controller own the next refresh batches. "
            "The full-profile refresh is **not complete**; every worker must still "
            "complete its live-frontier wrap and final reconciliation.\n\n"
        )
        marker = "## 2026-12-09 full-profile refresh recovery checkpoint"
        if marker not in readme:
            raise SystemExit("Could not find the README checkpoint insertion marker.")
        readme = readme.replace(marker, section + marker, 1)
        readme_path.write_text(readme, encoding="utf-8")

    print(json.dumps({
        "activated": True,
        "cursor_state_sha256": cursor_hash_before,
        "verified": summary,
        "cursors_reset": False,
        "full_profile_refresh_complete": False,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
