import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1153_page243_opening import KAVEN, KEARNY, OUT, build


class Page243OpeningTests(unittest.TestCase):
    def setUp(self):
        raw = json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(raw, build())
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_earlier_concert_work_is_not_immediate_or_last(self):
        affs = [a for a in self.bundle.affiliations if a.person_id == KAVEN]
        self.assertEqual(2, len(affs))
        self.assertTrue(all(a.relationship_type == "employment" for a in affs))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in affs))
        person, = (p for p in self.bundle.person_updates if p.person_id == KAVEN)
        self.assertEqual("documented_prewar_employer_found", person.research_status)
        self.assertIn("Severin Kavenoki", person.name_variants)

    def test_venezuelan_employer_is_last_before_active_service_not_oss(self):
        affiliation, = (a for a in self.bundle.affiliations if a.person_id == KEARNY)
        self.assertEqual("Standard Oil Company of Venezuela", affiliation.organization_name_as_found)
        self.assertEqual(("Venezuela", True, False), (affiliation.country, affiliation.last_civilian_pre_service,
                                                       affiliation.immediate_pre_oss))
        claim, = (c for c in self.bundle.claims if c.person_id == KEARNY)
        self.assertEqual("last_civilian_pre_service", claim.claim_type)
        self.assertEqual(2, sum(ref.support_type == "supports" for ref in claim.sources))
        self.assertIn("1944 OSS service followed Army duty", claim.temporal_assessment)

    def test_first_attempts_are_distinct_and_linked(self):
        attempts = self.bundle.research_attempts
        self.assertEqual(2, len(attempts))
        self.assertEqual({KAVEN, KEARNY}, {a.person_id for a in attempts if a.attempt_number == 1})
        self.assertTrue(all(a.rejection_reasons and a.next_action for a in attempts))
