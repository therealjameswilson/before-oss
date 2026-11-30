import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1154_page244_closing import CASES, OUT


class Page244ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.by_row = {int(a.key.rsplit("-", 1)[-1]): a for a in self.bundle.research_attempts}

    def test_no_namesake_or_first_search_becomes_a_claim_or_terminal_negative(self):
        self.assertEqual(set(CASES), set(self.by_row))
        self.assertEqual(20, len({a.person_id for a in self.by_row.values() if a.attempt_number == 1}))
        self.assertEqual({"needs_identity_review": 12, "requires_archival_review": 8},
                         Counter(u.research_status for u in self.bundle.person_updates))
        self.assertFalse(self.bundle.claims or self.bundle.affiliations or self.bundle.organizations)
        for row, case in CASES.items():
            attempt = self.by_row[row]
            self.assertIn(case[0], attempt.query_text.replace(".", ""))
            self.assertEqual(case[-3], attempt.next_action)
            self.assertEqual(case[-1], attempt.candidate_sources_rejected)

    def test_original_spelling_and_outlier_box_are_retained(self):
        self.assertIn("Robery", self.by_row[14].query_text)
        self.assertIn("Arthus", self.by_row[28].query_text)
        self.assertIn("Box 420", self.by_row[17].next_action)
        self.assertIn("Rexford Curtis Keller", self.by_row[37].rejection_reasons)
        self.assertIn("1956-01-05_BCR.pdf#page=12", self.by_row[37].research_notes)
