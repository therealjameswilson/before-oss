import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1073_opening_bundle import GAUL, GAVOOR, OUTPUT, build_bundle


class Page163OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_gaul_fellowship_and_degree_are_not_employment(self):
        roles = [a for a in self.bundle.affiliations if a.person_id == GAUL]
        self.assertEqual({a.relationship_type for a in roles}, {"student", "professional_affiliation"})
        self.assertEqual({a.end_date for a in roles}, {"1939", "1940"})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in roles))

    def test_gavoor_named_office_is_qualified_and_not_an_immediate_transfer(self):
        roles = [a for a in self.bundle.affiliations if a.person_id == GAVOOR]
        office = next(a for a in roles if a.relationship_type == "employment")
        self.assertEqual((office.start_date, office.employer_name_status, office.claim_confidence),
                         ("1941", "named", "medium"))
        self.assertFalse(office.immediate_pre_oss or office.last_civilian_pre_service)
        self.assertEqual({a.relationship_type for a in roles}, {"employment", "professional_affiliation"})
