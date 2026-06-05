import unittest
from datetime import datetime

from event_replay_workbench.workbench import ReplayEvent, ReplayWorkbench


class ReplayWorkbenchTest(unittest.TestCase):
    def test_skips_duplicate_object_fingerprint(self):
        events = [
            ReplayEvent("e1", "raw/file.csv", datetime.fromisoformat("2024-01-01T08:00:00"), 100),
            ReplayEvent("e2", "raw/file.csv", datetime.fromisoformat("2024-01-01T08:10:00"), 100),
        ]

        result = ReplayWorkbench().replay(
            events,
            from_date=datetime.fromisoformat("2024-01-01T00:00:00"),
            to_date=datetime.fromisoformat("2024-01-01T23:59:59"),
        )

        self.assertEqual(result["summary"]["processed"], 1)
        self.assertEqual(result["summary"]["skipped_duplicate"], 1)

    def test_failure_does_not_mark_event_processed(self):
        event = ReplayEvent("e1", "raw/bad.csv", datetime.fromisoformat("2024-01-01T08:00:00"), 100)
        workbench = ReplayWorkbench()

        result = workbench.replay(
            [event],
            from_date=datetime.fromisoformat("2024-01-01T00:00:00"),
            to_date=datetime.fromisoformat("2024-01-01T23:59:59"),
            fail_keys={"raw/bad.csv"},
        )

        self.assertEqual(result["summary"]["failed"], 1)
        self.assertNotIn(event.fingerprint, workbench.processed_fingerprints)


if __name__ == "__main__":
    unittest.main()

