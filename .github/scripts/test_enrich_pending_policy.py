import unittest

from enrich_pending_policy import (
    is_deferred_journal_cooldown,
    is_replayable_pending_cooldown_pause,
    is_replayable_periodic_remint_pause,
    is_retryable_periodic_remint_abort,
)


class DeferredJournalCooldownTests(unittest.TestCase):
    def test_pending_recent_error_is_deferred_when_cursor_advanced(self):
        self.assertTrue(is_deferred_journal_cooldown(
            pending_count=1, err_count=0, probe429_count=0, abort_reason=None
        ))

    def test_multiple_recent_journal_errors_are_deferred(self):
        self.assertTrue(is_deferred_journal_cooldown(
            pending_count=4, err_count=0, probe429_count=0, abort_reason=None
        ))

    def test_zero_pending_is_not_deferred(self):
        self.assertFalse(is_deferred_journal_cooldown(
            pending_count=0, err_count=0, probe429_count=0, abort_reason=None
        ))

    def test_current_fetch_error_is_not_misclassified_as_cooldown(self):
        self.assertFalse(is_deferred_journal_cooldown(
            pending_count=1, err_count=1, probe429_count=0, abort_reason=None
        ))

    def test_probe_429_is_not_misclassified_as_cooldown(self):
        self.assertFalse(is_deferred_journal_cooldown(
            pending_count=1, err_count=0, probe429_count=1, abort_reason=None
        ))

    def test_abort_is_not_misclassified_as_cooldown(self):
        self.assertFalse(is_deferred_journal_cooldown(
            pending_count=1, err_count=0, probe429_count=0,
            abort_reason="periodic re-mint unavailable"
        ))

    def test_replay_accepts_advanced_cursor_pending_only_checkpoint(self):
        progress = {
            "status": "paused",
            "last_pause_reason": "worker-0-has-pending-without-safe-retry",
            "last_run_id": 46808947060,
            "latest_workers": {"0": {
                "cursor_start": 1705290, "cursor_end": 1712700,
                "pending": 1, "err": 0, "probe429": 0, "abort_reason": None,
            }},
        }
        self.assertTrue(is_replayable_pending_cooldown_pause(progress))

    def test_replay_rejects_current_errors_and_unexpected_pause_reasons(self):
        progress = {
            "status": "paused",
            "last_pause_reason": "worker-0-has-pending-without-safe-retry",
            "last_run_id": 123,
            "latest_workers": {"0": {
                "pending": 1, "err": 1, "probe429": 0, "abort_reason": None
            }},
        }
        self.assertFalse(is_replayable_pending_cooldown_pause(progress))
        progress["latest_workers"]["0"]["err"] = 0
        progress["last_pause_reason"] = "worker-0-aborted-unexpected"
        self.assertFalse(is_replayable_pending_cooldown_pause(progress))

    def test_replay_requires_a_known_run_id_and_paused_state(self):
        progress = {
            "status": "paused",
            "last_pause_reason": "worker-0-has-pending-without-safe-retry",
            "last_run_id": 0,
            "latest_workers": {"0": {
                "pending": 1, "err": 0, "probe429": 0, "abort_reason": None
            }},
        }
        self.assertFalse(is_replayable_pending_cooldown_pause(progress))
        progress["last_run_id"] = 1
        progress["status"] = "running"
        self.assertFalse(is_replayable_pending_cooldown_pause(progress))


class PeriodicRemintRetryTests(unittest.TestCase):
    REASON = "periodic re-mint unavailable (BloxdThrottled); remaining candidates will resume next run"

    def test_accepts_runner_declared_safe_partial_stop(self):
        self.assertTrue(is_retryable_periodic_remint_abort(
            pending_count=610, err_count=0, probe429_count=0,
            abort_reason=self.REASON,
        ))

    def test_rejects_zero_pending_or_other_failure_modes(self):
        for values in (
            (0, 0, 0, self.REASON),
            (10, 1, 0, self.REASON),
            (10, 0, 1, self.REASON),
            (10, 0, 0, "re-mint unavailable after retries"),
            (10, 0, 0, "periodic re-mint unavailable (unknown)"),
        ):
            self.assertFalse(is_retryable_periodic_remint_abort(
                pending_count=values[0], err_count=values[1],
                probe429_count=values[2], abort_reason=values[3],
            ))

    def test_replays_only_exact_periodic_remint_pause_with_matching_worker(self):
        progress = {
            "status": "paused",
            "last_pause_reason": "worker-4-aborted-" + self.REASON,
            "last_run_id": 48094933066,
            "latest_workers": {"4": {
                "pending": 610, "err": 0, "probe429": 0,
                "abort_reason": self.REASON,
            }},
        }
        self.assertTrue(is_replayable_periodic_remint_pause(progress))
        progress["latest_workers"]["4"]["err"] = 1
        self.assertFalse(is_replayable_periodic_remint_pause(progress))
        progress["latest_workers"]["4"]["err"] = 0
        progress["last_pause_reason"] = "worker-4-aborted-re-mint unavailable after retries"
        self.assertFalse(is_replayable_periodic_remint_pause(progress))


if __name__ == "__main__":
    unittest.main()
