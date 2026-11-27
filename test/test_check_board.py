"""Tests for check_board.py pure functions. Stdlib unittest only."""
import unittest

from src.check_board import (
    Lock,
    parse_lock_table,
    lock_age_minutes,
    find_stale_locks,
    can_occupy,
    validate_sync_sections,
    count_proposals,
)

BOARD = """# Board

## Locks

| Resource | Holder | Since | Note |
| --- | --- | --- | --- |
| example-cloud-box | agent-b | 2026-11-26T10:00:00+08:00 | remote session |
| example-gateway | agent-a | 2026-11-26T09:00:00+08:00 | single poller |

## Registry

- agent-a: example-agent-a
- agent-b: example-agent-b
"""

SYNC = """# Sync — agent-a

### 1. Task progress
### 2. New or changed resources
### 3. Rules and config changes
### 4. In progress and todos
### 5. Resource occupancy
"""


class TestBoard(unittest.TestCase):
    def test_parse_lock_table(self):
        locks = parse_lock_table(BOARD)
        self.assertEqual(len(locks), 2)
        self.assertEqual(locks[0].resource, "example-cloud-box")
        self.assertEqual(locks[0].holder, "agent-b")
        self.assertEqual(locks[1].note, "single poller")

    def test_parse_lock_table_rejects_bad_row(self):
        with self.assertRaises(ValueError):
            parse_lock_table("## Locks\n| only one cell |\n")

    def test_lock_age_minutes(self):
        lock = Lock("r", "agent-a", "2026-11-26T10:00:00+08:00")
        self.assertEqual(lock_age_minutes(lock, "2026-11-26T11:30:00+08:00"), 90)

    def test_find_stale_locks(self):
        locks = parse_lock_table(BOARD)
        stale = find_stale_locks(locks, "2026-11-26T11:00:00+08:00", 60)
        self.assertEqual([l.resource for l in stale], ["example-gateway"])
        # At 10:30 the gateway lock (since 09:00) is 90 minutes old: stale.
        self.assertEqual(find_stale_locks(locks, "2026-11-26T10:30:00+08:00", 60), [locks[1]])
        # At 09:30 nothing is older than 60 minutes.
        self.assertEqual(find_stale_locks(locks, "2026-11-26T09:30:00+08:00", 60), [])

    def test_can_occupy(self):
        locks = parse_lock_table(BOARD)
        self.assertTrue(can_occupy(locks, "free-resource", "agent-a"))
        self.assertTrue(can_occupy(locks, "example-cloud-box", "agent-b"))
        self.assertFalse(can_occupy(locks, "example-cloud-box", "agent-a"))

    def test_validate_sync_sections(self):
        self.assertEqual(validate_sync_sections(SYNC), [])
        self.assertEqual(
            validate_sync_sections("# Sync\n### 1. Task progress\n"),
            [
                "2. New or changed resources",
                "3. Rules and config changes",
                "4. In progress and todos",
                "5. Resource occupancy",
            ],
        )

    def test_count_proposals(self):
        text = "- [ ] proposal one\n- [x] proposal two\n- [~] proposal three\n- [ ] proposal four\n"
        self.assertEqual(count_proposals(text), {"pending": 2, "approved": 1, "rejected": 1})


if __name__ == "__main__":
    unittest.main()
