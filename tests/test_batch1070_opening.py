import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1070_opening_bundle import GALLE, GILLE, OUTPUT, build_bundle


class Batch1070OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_named_earlier_work_is_separate_from_unnamed_last_civilian_work(self):
        press = next(a for a in self.bundle.affiliations if a.last_civilian_pre_service)
        earlier = next(a for a in self.bundle.affiliations if a.organization_key == "stampa-libera")
        law = next(a for a in self.bundle.affiliations if a.role_title == "lawyer")
        self.assertIsNone(press.organization_key)
        self.assertFalse(earlier.last_civilian_pre_service)
        self.assertEqual(law.relationship_type, "unknown")
        self.assertFalse(any(a.immediate_pre_oss for a in self.bundle.affiliations))

    def test_suspected_duplicate_does_not_inherit_affiliations(self):
        self.assertEqual({a.person_id for a in self.bundle.affiliations}, {GALLE})
        duplicate = next(u for u in self.bundle.person_updates if u.person_id == GILLE)
        self.assertTrue(duplicate.manual_review_required)
        self.assertEqual(duplicate.research_status, "needs_identity_review")
        self.assertTrue(all(c.publication_status == "withheld_low_confidence"
                            for c in self.bundle.claims if c.person_id == GILLE))
