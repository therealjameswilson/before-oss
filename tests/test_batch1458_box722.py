import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1458_box722_closeout import OUT, P, ROWS, roles


class Box722ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_all_27_filings_have_distinct_attempts(self):
        attempts = self.b.research_attempts
        self.assertEqual({a.key for a in attempts}, {f"{P}p{g}-attempt-{r}" for g,r in ROWS})
        self.assertEqual(len({a.person_id for a in attempts}),27)
        self.assertTrue(all(a.outcome=="source_reviewed" and a.completed_at for a in attempts))
        self.assertNotIn(f"{P}p433-attempt-25",{a.key for a in attempts})

    def test_everett_reserve_event_stays_on_the_compatible_record(self):
        cases = {a.key:a.person_id for a in self.b.research_attempts}
        self.assertNotEqual(cases[P+"p433-attempt-38"],cases[P+"p433-attempt-39"])
        self.assertIn("Reserve Corps",roles((433,38))[0]["role"])
        self.assertEqual(roles((433,39)),[])
        occupation, = (a for a in self.b.affiliations if a.key=="everett-h-smith-occupation-b887")
        self.assertEqual(occupation.person_id,cases[P+"p433-attempt-38"])
        self.assertEqual(occupation.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertIsNone(occupation.organization_key)
        conflict, = (c for c in self.b.claims if c.key=="identity-everett-h-smith-conflict-b887")
        self.assertNotIn("Edward H Smith",conflict.evidence_paraphrase)

    def test_oil_lead_is_private_and_columbia_namesake_is_not_attributed(self):
        candidate, = (c for c in self.b.claims if c.key==P+"p433-foy-station-candidate")
        self.assertEqual(candidate.publication_status,"withheld_low_confidence")
        self.assertEqual(candidate.claim_confidence,"low")
        self.assertFalse(any(a.person_id==candidate.person_id for a in self.b.affiliations))
        self.assertEqual(roles((434,12)),[])

    def test_early_intakes_are_not_transfers(self):
        for pos in ((433,37),(434,9)):
            intake, = roles(pos)
            self.assertEqual(intake["basis"],"documented_prewar")
            self.assertFalse(intake["immediate"])
