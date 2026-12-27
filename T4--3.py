"""Three requested checks for duplicate and revision handling."""

import sqlite3
import unittest

from sync_readings import create_schema, save_rows


def reading(revision, temperature):
    return {"reading_id": "LS01-000001", "revision": str(revision),
            "ts": "2026-11-19T00:00:00+05:30", "temp_c": str(temperature),
            "load_kg": "1300", "fan_on": "1", "power": "grid"}


class IncrementalSyncTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        create_schema(self.db)

    def tearDown(self):
        self.db.close()

    def test_running_twice_does_not_add_duplicates(self):
        row = reading(1, 22.3)
        save_rows(self.db, "LS01", [row])
        result = save_rows(self.db, "LS01", [row])
        count = self.db.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
        assert count == 1
        assert result == {"new": 0, "corrected": 0, "unchanged": 1}

    def test_higher_revision_replaces_old_value(self):
        save_rows(self.db, "LS01", [reading(1, 22.3)])
        result = save_rows(self.db, "LS01", [reading(2, 23.1)])
        stored = self.db.execute("SELECT revision, temp_c FROM readings").fetchone()
        assert stored == (2, 23.1)
        assert result["corrected"] == 1

    def test_older_revision_does_not_replace_new_value(self):
        save_rows(self.db, "LS01", [reading(2, 23.1)])
        result = save_rows(self.db, "LS01", [reading(1, 22.3)])
        stored = self.db.execute("SELECT revision, temp_c FROM readings").fetchone()
        assert stored == (2, 23.1)
        assert result["unchanged"] == 1


if __name__ == "__main__":
    unittest.main()
