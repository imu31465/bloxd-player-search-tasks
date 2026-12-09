"""Safe classification for journal-cooldown and re-mint pending rows.

The source runner seeds pending_ids with recent error-journal entries before
fetching. Those rows are intentionally skipped until the ten-minute cooldown
expires, and choose_resume_cursor pins the persisted cursor to the earliest
pending ID. A periodic SP re-mint can also be throttled after a successful
partial batch; the runner explicitly retains the remaining candidates for the
next invocation.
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


def is_retryable_periodic_remint_abort(
    *,
    pending_count: int,
    err_count: int,
    probe429_count: int,
    abort_reason: str | None,
) -> bool:
    """Recognize only the runner's explicit safe-to-resume periodic re-mint stop."""
    try:
        pending = int(pending_count)
        errors = int(err_count)
        probe429 = int(probe429_count)
    except (TypeError, ValueError):
        return False
    return (
        pending > 0
        and errors == 0
        and probe429 == 0
        and isinstance(abort_reason, str)
        and abort_reason.startswith("periodic re-mint unavailable (BloxdThrottled)")
    )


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
    return _known_worker(progress, match.group(1)) is not None and is_deferred_journal_cooldown(
        pending_count=_known_worker(progress, match.group(1)).get("pending", 0),
        err_count=_known_worker(progress, match.group(1)).get("err", 0),
        probe429_count=_known_worker(progress, match.group(1)).get("probe429", 0),
        abort_reason=_known_worker(progress, match.group(1)).get("abort_reason"),
    )


def is_replayable_periodic_remint_pause(progress: Any) -> bool:
    """Replay the exact prior run when it stopped only at a safe periodic re-mint boundary."""
    if not isinstance(progress, dict) or progress.get("status") != "paused":
        return False
    match = re.fullmatch(
        r"worker-([0-9])-aborted-periodic re-mint unavailable \\(BloxdThrottled\\)(?:;.*)?"
        str(progress.get("last_pause_reason") or ""),
    )
    if match is None:
        return False
    worker = _known_worker(progress, match.group(1))
    return worker is not None and is_retryable_periodic_remint_abort(
        pending_count=worker.get("pending", 0),
        err_count=worker.get("err", 0),
        probe429_count=worker.get("probe429", 0),
        abort_reason=worker.get("abort_reason"),
    )


def _known_worker(progress: dict[str, Any], shard: str) -> dict[str, Any] | None:
    try:
        if int(progress.get("last_run_id") or 0) <= 0:
            return None
    except (TypeError, ValueError):
        return None
    workers = progress.get("latest_workers")
    if not isinstance(workers, dict):
        return None
    worker = workers.get(shard)
    return worker if isinstance(worker, dict) else None
