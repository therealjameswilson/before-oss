import sqlite3
import unittest

from scripts.audit_personnel_flag_history import audit
from scripts.restore_batch1622_personnel_flags import repair


class PersonnelFlagHistoryTests(unittest.TestCase):
    def test_lost_then_restored_not_reported_as_still_lost(self):
        observed = audit([
            ("before", {"person": ("commissioned_army_officer", 1, 0)}, 1),
            ("blanked", {"person": ("commissioned_army_officer", None, None)}, 2),
            ("restored", {"person": ("commissioned_army_officer", 1, 0)}, 2),
        ])
        self.assertEqual(observed["blanking_events"], {"commissioned_officer": 1, "allied_or_foreign_personnel": 1})
        self.assertEqual(observed["review_candidates"], [])

    def test_unordered_history_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "attempt count decreases"):
            audit([("new", {}, 4), ("old", {}, 3)])

    def test_audited_repair_rejects_later_different_value(self):
        edits = {"person": [{"field": "commissioned_officer", "previous_value": 1,
                            "prior_category": "commissioned_army_officer",
                            "prior_checkpoint": "old", "first_blank_checkpoint": "blanked"}]}
        with sqlite3.connect(":memory:") as db:
            db.execute("""CREATE TABLE person_entities(person_id TEXT PRIMARY KEY,
                          personnel_category TEXT, commissioned_officer INT, updated_at TEXT)""")
            db.execute("""INSERT INTO person_entities
                          VALUES ('person', 'commissioned_army_officer', 0, 'later')""")
            db.commit()
            with self.assertRaisesRegex(ValueError, "Later adjudication"):
                repair(db, edits, "fixture")
            value, timestamp = db.execute("SELECT commissioned_officer,updated_at FROM person_entities").fetchone()
            self.assertEqual((value, timestamp), (0, "later"))
        db.close()
