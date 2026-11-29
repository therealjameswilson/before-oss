"""Protect the corrected chronology and evidence boundaries for page 197."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1107_page197_opening as opening


class Page197OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_review_attempts_and_fixture(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({a.person_id: a.attempt_number for a in self.bundle.research_attempts},
                         {opening.RICHARD: 15, opening.GORDON: 1, opening.KAMEO: 1, opening.TSURU: 1, opening.HASKELL: 1})

    def test_wisconsin_is_not_immediate(self):
        wisconsin, coi, minnesota = [a for a in self.bundle.affiliations if a.person_id == opening.RICHARD]
        self.assertEqual(wisconsin.key, opening.WISCONSIN)
        self.assertEqual(wisconsin.relationship_type, "employment")
        self.assertTrue(wisconsin.last_civilian_pre_service)
        self.assertFalse(wisconsin.immediate_pre_oss)
        self.assertIsNone(wisconsin.end_date)
        self.assertTrue(coi.immediate_pre_oss)
        self.assertEqual(coi.relationship_type, "government_assignment")
        self.assertIsNone(coi.employer_name_status)
        self.assertFalse(coi.last_civilian_pre_service)
        self.assertEqual((minnesota.start_date, minnesota.end_date), ("1924", "1940"))
        correction = next(c for c in self.bundle.claims if c.key == "immediate-richard-hartshorne-wisconsin")
        self.assertEqual(correction.claim_type, "last_civilian_pre_service")
        self.assertTrue(any(s.support_type == "contradicts" and s.source_key.endswith("mcmaster")
                            for s in correction.sources))

    def test_later_oss_role_and_probable_matches_cannot_supply_employers(self):
        self.assertEqual({a.person_id for a in self.bundle.affiliations}, {opening.RICHARD, opening.HASKELL})
        gordon = next(c for c in self.bundle.claims if c.person_id == opening.GORDON)
        self.assertEqual((gordon.claim_type, gordon.publication_status), ("identity", "published"))
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" for c in self.bundle.claims
                            if c.person_id in {opening.KAMEO, opening.TSURU}))

    def test_haskell_assignment_is_dated_without_an_assumed_transition(self):
        h = next(a for a in self.bundle.affiliations if a.person_id == opening.HASKELL)
        self.assertEqual((h.start_date, h.relationship_type), ("1943-03-01", "military_assignment"))
        self.assertEqual((h.identity_confidence, h.claim_confidence), ("confirmed", "medium"))
        self.assertEqual((h.pre_oss_temporal_basis, h.publication_status),
                         ("temporal_relation_uncertain", "publish_qualified"))
        self.assertFalse(h.immediate_pre_oss or h.last_civilian_pre_service)
