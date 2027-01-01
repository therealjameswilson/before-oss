import sqlite3
import unittest

from scripts.apply_candidate_decisions import apply_candidate_decisions


class ArmyPacketCandidateReviewTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE candidate_matches(candidate_match_id TEXT PRIMARY KEY, match_assessment TEXT,
                evidence_json TEXT, rejection_reason TEXT, updated_at TEXT);
            INSERT INTO candidate_matches VALUES ('target', 'unreviewed', '{}', NULL, 'old');
            INSERT INTO candidate_matches VALUES ('other', 'unreviewed', '{}', NULL, 'old');
        """)
        self.accept = ("accepted", '{"review_assessment":"name and original record agree"}', None, "new", "target")

    def test_replay_matches_and_does_not_change_other_candidates(self):
        apply_candidate_decisions(self.db, [self.accept])
        expected = list(self.db.execute("SELECT * FROM candidate_matches ORDER BY candidate_match_id"))
        apply_candidate_decisions(self.db, [self.accept])
        self.assertEqual(list(self.db.execute("SELECT * FROM candidate_matches ORDER BY candidate_match_id")), expected)
        self.assertEqual(expected[0], ("other", "unreviewed", "{}", None, "old"))

    def test_review_drift_rolls_back_the_transaction(self):
        apply_candidate_decisions(self.db, [self.accept])
        next_case = ("rejected", "{}", "Name difference", "later", "other")
        changed = ("plausible", "{}", None, "later", "target")
        with self.assertRaisesRegex(ValueError, "changed after baseline"):
            apply_candidate_decisions(self.db, [next_case, changed])
        self.assertEqual(self.db.execute("SELECT match_assessment FROM candidate_matches WHERE candidate_match_id='other'").fetchone()[0], "unreviewed")
