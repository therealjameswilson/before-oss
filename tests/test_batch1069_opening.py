import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1069_opening_bundle import FUSSLER, GALE, OUTPUT, build_bundle


class Batch1069OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_gale_earlier_jobs_do_not_assume_an_immediate_transition(self):
        affiliations = [a for a in self.bundle.affiliations if a.person_id == GALE]
        self.assertEqual({a.organization_key for a in affiliations}, {"michigan", "coi", "berkeley", "salt"})
        coi = next(a for a in affiliations if a.organization_key == "coi")
        self.assertEqual(coi.relationship_type, "government_assignment")
        self.assertEqual(coi.pre_oss_temporal_basis, "probable_immediate")
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in affiliations))

    def test_fussler_foia_request_is_not_oss_service_evidence(self):
        (role,) = [a for a in self.bundle.affiliations if a.person_id == FUSSLER]
        self.assertEqual(role.identity_confidence, "probable")
        self.assertEqual(role.claim_confidence, "medium")
        (claim,) = [c for c in self.bundle.claims if c.person_id == FUSSLER]
        self.assertEqual(claim.publication_status, "publish_qualified")
        self.assertEqual(next(s for s in claim.sources if s.source_key.endswith("-foia")).support_type, "context_only")
