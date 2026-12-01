"""Page 277 exact fields do not advance namesake or student-employer guesses."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page277ArmyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.research = Path(__file__).resolve().parents[1] / "research"
        cls.bundle = EvidenceBundle.model_validate_json(
            (cls.research/"evidence-page277-army_batch-1187_2026-12-01.json").read_text(encoding="utf-8"))

    def test_name_or_identity_holds_do_not_publish_card_occupations(self):
        path = self.research/"army_review_decisions_2026-12-01_batch1187_page277_army.csv"
        with path.open(encoding="utf-8",newline="") as f:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(f)), {"accepted":12,"plausible":3})
        held = {u.person_id for u in self.bundle.person_updates if u.research_status == "needs_identity_review"}
        self.assertEqual(len(held),3)
        self.assertFalse(any(a.person_id in held for a in self.bundle.affiliations))

    def test_post_creation_categories_are_qualified_and_do_not_name_employers(self):
        self.assertEqual(len(self.bundle.research_attempts),15)
        self.assertEqual(len(self.bundle.affiliations),12)
        self.assertEqual({a.claim_confidence for a in self.bundle.affiliations},{"medium"})
        self.assertEqual({a.publication_status for a in self.bundle.affiliations},{"publish_qualified"})
        self.assertTrue(all(a.employer_name_status is None for a in self.bundle.affiliations))
        self.assertTrue(all(not a.immediate_pre_oss for a in self.bundle.affiliations))
        self.assertEqual(sum(a.relationship_type == "student" for a in self.bundle.affiliations),3)
