"""Prevent a law degree or planned legal practice becoming an employer."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1111_page201_hector as hector


class Page201HectorTests(unittest.TestCase):
    def test_period_education_is_published_but_lend_lease_chronology_is_held(self):
        bundle = EvidenceBundle.model_validate(hector.build())
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(hector.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({a.organization_name_as_found for a in bundle.affiliations}, {"Williams College", "Yale Law School"})
        self.assertTrue(all(a.relationship_type == "student" and not a.employer_name_status
                            and not a.immediate_pre_oss and not a.last_civilian_pre_service for a in bundle.affiliations))
        withheld, = [c for c in bundle.claims if c.publication_status == "withheld_low_confidence"]
        self.assertIn("Lend-Lease", withheld.claim_text)
        self.assertIsNone(withheld.affiliation_key)
        self.assertTrue(any(s.key.endswith("period") and "p. 159" in s.locator for s in bundle.sources))
