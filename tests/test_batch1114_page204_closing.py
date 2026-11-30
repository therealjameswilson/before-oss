"""Verify page 204 first-review closure and the difference between 1935 and later service."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1114_page204_army_careers as army
from scripts import generate_batch1114_page204_closing as closing
from scripts import generate_batch1114_page204_opening as opening


class Page204ClosureTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_distinct_first_reviews_match_replay(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        bundles = [self.bundle, EvidenceBundle.model_validate(army.build()[0]), EvidenceBundle.model_validate(opening.build())]
        attempts = [a for b in bundles for a in b.research_attempts]
        self.assertEqual(21, len(self.bundle.research_attempts))
        self.assertEqual((43, 43), (len(attempts), len({a.person_id for a in attempts})))
        self.assertTrue(all(a.attempt_number == 1 for a in attempts))

    def test_military_observation_does_not_name_a_branch_or_employer(self):
        a, = self.bundle.affiliations
        self.assertEqual((closing.CLEMET, "military_assignment", "Inf. Team", "publish_qualified"),
                         (a.person_id, a.relationship_type, a.organization_name_as_found, a.publication_status))
        self.assertIsNone(a.organization_key)
        self.assertIsNone(a.employer_name_status)
        self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        self.assertEqual({"identity", "other_pre_oss_affiliation"},
                         {c.claim_type for c in self.bundle.claims if c.person_id == closing.CLEMET})

    def test_hepburn_and_expansions_do_not_supply_prior_jobs(self):
        hep, = [c for c in self.bundle.claims if c.person_id == closing.HEPBURN]
        self.assertEqual("identity", hep.claim_type)
        self.assertIsNone(hep.affiliation_key)
        self.assertTrue(all(c.affiliation_key is None for c in self.bundle.claims if c.person_id != closing.CLEMET))
        self.assertTrue(all(not p.name_variants for p in self.bundle.person_updates))
