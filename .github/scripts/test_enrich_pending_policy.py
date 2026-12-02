import unittest

from enrich_pending_policy import (
    is_deferred_journal_cooldown,
    is_replayable_pending_cooldown_pause,
)


class DeferredJournalCooldownTests(unittest.TestCase):
    def test_pending_recent_error_is_deferred_when_cursor_advanced(self):
        # Cursor_end is pinned to the earliest pending ID, which may be later
        # than cursor_start. Cursor movement must not defeat cooldown handling.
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
            "latest_workers": {
                "0": {
                    "cursor_start": 1705290, "cursor_end": 1712700,
                    "pending": 1, "err": 0, "probe429": 0,
                    "abort_reason": None,
                }
            },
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


if __name__ == "__main__":
    unittest.main()
