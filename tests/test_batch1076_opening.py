import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1076_opening_bundle import GERBNER, GETZELS, LT, OUTPUT, build_bundle


class Page166OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_separate_lieutenant_disposition_does_not_inherit_affiliations(self):
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, {GERBNER, LT, GETZELS})
        review, = [u for u in self.bundle.person_updates if u.person_id == LT]
        self.assertEqual(review.research_status, "needs_identity_review")
        self.assertTrue(review.manual_review_required)
        self.assertNotIn(LT, {c.person_id for c in self.bundle.claims})
        self.assertNotIn(LT, {a.person_id for a in self.bundle.affiliations})

    def test_gerbner_employer_and_transfer_have_distinct_roles(self):
        job, = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        transfer, = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual((job.person_id, job.organization_key), (GERBNER, "chronicle"))
        self.assertEqual((transfer.relationship_type, transfer.organization_key), ("military_assignment", "us-army"))
        self.assertFalse(job.last_civilian_pre_service)

    def test_getzels_has_student_roles_and_only_a_qualified_occupation(self):
        study = [a for a in self.bundle.affiliations if a.person_id == GETZELS]
        self.assertEqual({a.organization_key for a in study}, {"brooklyn", "columbia"})
        self.assertTrue(all(a.relationship_type == "student" for a in study))
        job, = [c for c in self.bundle.claims if c.person_id == GETZELS and c.claim_type == "occupation"]
        self.assertEqual((job.claim_confidence, job.publication_status), ("medium", "publish_qualified"))
        self.assertIsNone(job.affiliation_key)
