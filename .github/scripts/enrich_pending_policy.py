"""Safe classification for journal-cooldown pending rows in enrichment runs.

The source runner seeds pending_ids with recent error-journal entries before
fetching. Those rows are intentionally skipped until the ten-minute cooldown
expires, and choose_resume_cursor pins the persisted cursor to the earliest
pending ID. They therefore appear as pending>0 with no current-run error,
probe 429, or abort reason, even when cursor_start != cursor_end.
"""
from __future__ import annotations

import re
from typing import Any


def is_deferred_journal_cooldown(
    *,
    pending_count: int,
    err_count: int,
    probe429_count: int,
    abort_reason: str | None,
) -> bool:
    """Return true only for pending rows deferred by the existing journal cooldown."""
    try:
        pending = int(pending_count)
        errors = int(err_count)
        probe429 = int(probe429_count)
    except (TypeError, ValueError):
        return False
    return pending > 0 and errors == 0 and probe429 == 0 and abort_reason is None


def is_replayable_pending_cooldown_pause(progress: Any) -> bool:
    """Allow replay only for the exact legacy pause this policy safely resolves."""
    if not isinstance(progress, dict) or progress.get("status") != "paused":
        return False
    match = re.fullmatch(
        r"worker-([0-9])-has-pending-without-safe-retry",
        str(progress.get("last_pause_reason") or ""),
    )
    if match is None:
        return False
    try:
        if int(progress.get("last_run_id") or 0) <= 0:
            return False
    except (TypeError, ValueError):
        return False
    workers = progress.get("latest_workers")
    if not isinstance(workers, dict):
        return False
    worker = workers.get(match.group(1))
    if not isinstance(worker, dict):
        return False
    return is_deferred_journal_cooldown(
        pending_count=worker.get("pending", 0),
        err_count=worker.get("err", 0),
        probe429_count=worker.get("probe429", 0),
        abort_reason=worker.get("abort_reason"),
    )
