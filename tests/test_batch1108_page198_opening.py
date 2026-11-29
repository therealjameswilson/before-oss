"""Keep allied identity evidence separate from a U.S. appointment."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1108_page198_opening as opening


class Page198OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_bundle_and_three_first_reviews(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1},
                         {opening.HAUGE, opening.HAUKELID, opening.HAVILAND})

    def test_only_documented_engineering_firm_is_employment(self):
        named = [a for a in self.bundle.affiliations if a.employer_name_status == "named"]
        self.assertEqual(len(named), 1)
        self.assertEqual((named[0].person_id, named[0].organization_name_as_found, named[0].start_date),
                         (opening.HAUKELID, "Haukelid og Five A/S", "1938"))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_hauge_not_commissioned_by_inference_and_haviland_stays_a_lead(self):
        hauge = next(p for p in self.bundle.person_updates if p.person_id == opening.HAUGE)
        self.assertIsNone(hauge.commissioned_officer)
        self.assertEqual({a.relationship_type for a in self.bundle.affiliations if a.person_id == opening.HAUGE},
                         {"professional_affiliation", "government_assignment"})
        self.assertEqual([c.publication_status for c in self.bundle.claims if c.person_id == opening.HAVILAND],
                         ["withheld_low_confidence"])
