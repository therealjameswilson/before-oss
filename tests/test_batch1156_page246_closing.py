import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1156_page246_closing import CASES, OUT


class Page246ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.attempts = {int(a.key.rsplit("-", 1)[-1]): a for a in self.bundle.research_attempts}

    def test_every_remaining_entry_has_one_review_without_unproven_claims(self):
        self.assertEqual(set(CASES), set(self.attempts))
        self.assertEqual(28, len({a.person_id for a in self.attempts.values() if a.attempt_number == 1}))
        self.assertEqual({"needs_identity_review": 19, "requires_archival_review": 9},
                         Counter(u.research_status for u in self.bundle.person_updates))
        self.assertFalse(self.bundle.affiliations or self.bundle.claims)

    def test_inaccessible_and_postwar_evidence_stay_qualified(self):
        self.assertEqual(2, self.attempts[10].sources_reviewed)
        self.assertIn("item not inspected", self.attempts[10].research_notes)
        self.assertIn("after the war", self.attempts[18].research_notes)
        self.assertIn("not establish any allegation", self.attempts[35].research_notes)
        for first, second in [(20, 21), (36, 37)]:
            self.assertNotEqual(self.attempts[first].person_id, self.attempts[second].person_id)
