import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1157_page247_opening import OUT


class Page247OpeningTests(unittest.TestCase):
    def test_army_categories_do_not_become_employers_or_last_jobs(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.assertEqual(3, len({a.person_id for a in bundle.research_attempts if a.attempt_number == 1}))
        self.assertEqual({"high": 2, "medium": 1}, Counter(a.claim_confidence for a in bundle.affiliations))
        self.assertEqual(3, len(bundle.claims))
        for affiliation in bundle.affiliations:
            self.assertIsNone(affiliation.organization_key)
            self.assertIsNone(affiliation.organization_name_as_found)
            self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)
        qualified, = (a for a in bundle.affiliations if a.claim_confidence == "medium")
        self.assertEqual("publish_qualified", qualified.publication_status)
        self.assertEqual("temporal_relation_uncertain", qualified.pre_oss_temporal_basis)
        self.assertIn("1943-02-18", qualified.date_precision)
