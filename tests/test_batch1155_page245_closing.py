import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1155_page245_closing import CASES, OUT


class Page245ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.by_row = {int(a.key.rsplit("-", 1)[-1]): a for a in self.bundle.research_attempts}

    def test_all_named_rows_have_first_attempts_without_a_negative_terminal_claim(self):
        self.assertEqual(set(CASES), set(self.by_row))
        self.assertEqual(27, len({attempt.person_id for attempt in self.by_row.values()}))
        self.assertTrue(all(attempt.attempt_number == 1 for attempt in self.by_row.values()))
        self.assertEqual({"needs_identity_review": 19, "requires_archival_review": 8},
                         Counter(u.research_status for u in self.bundle.person_updates))
        self.assertFalse(self.bundle.affiliations or self.bundle.claims)

    def test_namesakes_and_inaccessible_lead_remain_distinct(self):
        self.assertNotEqual(self.by_row[4].person_id, self.by_row[29].person_id)
        self.assertIn("page 244", self.by_row[16].query_text)
        self.assertIn("inaccessible in this review", self.by_row[31].research_notes)
        self.assertEqual(2, self.by_row[31].sources_reviewed)
