"""Protect the military, civilian and education boundaries for page 284."""
from collections import Counter
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

PATH = Path(__file__).resolve().parents[1] / "research/evidence-page284-documentary_batch-1194_2026-12-01.json"


class Page284DocumentaryTests(unittest.TestCase):
    def test_documentary_first_reviews_have_two_named_employers(self):
        b = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        self.assertEqual(Counter(a.attempt_number for a in b.research_attempts),{1:3})
        self.assertEqual(Counter(a.claim_confidence for a in b.affiliations),{"high":10})
        self.assertEqual({a.organization_name_as_found for a in b.affiliations
                          if a.employer_name_status=="named"},
                         {"Wah Chang Trading Corporation","West Junior High School in Madison"})
        self.assertTrue(all(a.sources for a in b.claims))

    def test_lowe_last_civilian_employer_is_not_immediate_pre_oss(self):
        b = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        last, = [a for a in b.affiliations if a.last_civilian_pre_service]
        self.assertEqual(last.organization_name_as_found,"Wah Chang Trading Corporation")
        self.assertFalse(last.immediate_pre_oss)
        self.assertTrue(all(a.employer_name_status is None for a in b.affiliations
                            if a.relationship_type in {"student","professional_affiliation","military_assignment"}))
