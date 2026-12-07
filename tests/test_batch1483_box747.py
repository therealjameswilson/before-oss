import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1483_box747_closeout import OCCS, OUT, P


class Box747ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.attempt = {a.key: a for a in bundle.research_attempts}
        cls.update = {u.person_id: u for u in bundle.person_updates}

    def pid(self, r):
        return self.attempt[P+f"attempt-{r}"].person_id

    def test_box748_interloper_and_duplicate_name_pairs(self):
        self.assertEqual(set(self.attempt), {P+f"attempt-{r}" for r in range(7,32) if r!=25})
        self.assertEqual(len(self.update),24)
        for a,b in ((15,16),(20,21)):
            self.assertNotEqual(self.pid(a),self.pid(b))
            for p in (self.pid(a),self.pid(b)):
                self.assertEqual(self.update[p].identity_status,"ambiguous")
        self.assertEqual(self.claim[P+"mary-stewart-candidate"].publication_status,"withheld_low_confidence")
        self.assertFalse(any(a.person_id==self.pid(7) for a in self.aff.values()))

    def test_oswald_corroboration_does_not_date_posting_or_civilian_employer(self):
        military=self.aff["oswald-stewart-army-anti-aircraft-b917"]
        self.assertTrue(military.immediate_pre_oss)
        self.assertFalse(military.last_civilian_pre_service)
        self.assertIsNone(military.start_date)
        self.assertIsNone(military.end_date)
        self.assertEqual(military.relationship_type,"military_assignment")
        self.assertIn(P+"citizen",{s.source_key for s in self.claim["immediate-oswald-stewart-army-b917"].sources})
        self.assertEqual(self.aff["oswald-stewart-mit-student-b917"].relationship_type,"student")

    def test_narrower_claim_for_oddberg_unit_and_probable_stewen_identity(self):
        military=self.aff[P+"14-1"]
        self.assertEqual((military.pre_oss_temporal_basis,military.claim_confidence,military.publication_status),
                         ("probable_immediate","medium","publish_qualified"))
        self.assertEqual(self.update[self.pid(12)].identity_status,"probable")
        professor=self.aff[P+"12-1"]
        self.assertEqual(professor.relationship_type,"military_assignment")
        self.assertFalse(professor.immediate_pre_oss or professor.last_civilian_pre_service)
        for r in (20,21):
            consult=self.aff[f"ernest-c-stiefel-board-economic-warfare-row{r}-b917"]
            self.assertFalse(consult.immediate_pre_oss)
            self.assertEqual(consult.publication_status,"withheld_low_confidence")

    def test_army_dates_stay_on_intake(self):
        for r,(stem,batch) in OCCS.items():
            intake=self.aff[P+f"{r}-1"]
            self.assertFalse(intake.immediate_pre_oss or intake.last_civilian_pre_service)
            self.assertIsNotNone(intake.start_date)
            earlier=self.aff[f"{stem}-occupation-b{batch}"]
            self.assertIsNone(earlier.end_date)
            self.assertEqual(earlier.relationship_type,"unknown")
        self.assertFalse(any(a.person_id==self.pid(31) for a in self.aff.values()))
