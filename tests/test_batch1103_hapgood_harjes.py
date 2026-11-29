import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1103_hapgood_harjes as batch


class HapgoodHarjesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.payload)

    def test_first_attempts_replay_and_employment_is_earlier_only(self):
        self.assertEqual(json.loads(batch.OUTPUT.read_text(encoding="utf-8")), self.payload)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, {batch.HAPGOOD, batch.HARJES})
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        [role] = self.bundle.affiliations
        self.assertEqual(role.person_id, batch.HAPGOOD)
        self.assertEqual(role.organization_name_as_found, "Provincetown Community Center")
        self.assertEqual(role.claim_confidence, "high")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)

    def test_handcrafts_and_harjes_do_not_enter_verified_employers(self):
        withheld = [c for c in self.bundle.claims if c.publication_status == "withheld_low_confidence"]
        self.assertEqual(len(withheld), 2)
        self.assertTrue(all(c.affiliation_key is None for c in withheld))
        [harjes] = [p for p in self.bundle.person_updates if p.person_id == batch.HARJES]
        self.assertEqual(harjes.identity_status, "probable")
        self.assertEqual(harjes.research_status, "needs_identity_review")
