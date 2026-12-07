import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1485_box749_closeout import OCC_KEYS, OUT, P


class Box749ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.attempt = {x.key: x for x in data.research_attempts}
        cls.aff = {x.key: x for x in data.affiliations}
        cls.claim = {x.key: x for x in data.claims}

    def test_preserved_noncontiguous_batch_and_conflicting_middle_initial(self):
        self.assertEqual(set(self.attempt), {P+f"attempt-{r}" for r in (10,*range(14,43))})
        for r in (18,26):
            pid = self.attempt[P+f"attempt-{r}"].person_id
            self.assertFalse(any(a.person_id == pid for a in self.aff.values()))
        self.assertEqual(self.claim["conflict-james-k-stokes-b920"].claim_confidence, "conflicting")

    def test_reserve_accession_does_not_become_active_posting_or_employer(self):
        for row, person in OCC_KEYS.items():
            a = self.aff[person+"-occupation-"+("b919" if row == 22 else "b920")]
            self.assertIsNone(a.end_date)
            self.assertIsNone(a.organization_key)
            self.assertEqual(a.relationship_type, "unknown")
            self.assertFalse(a.immediate_pre_oss)
            if row in (25,35):
                self.assertIn("Reserve accession", a.date_precision)
                self.assertFalse(any(x.person_id == a.person_id and x.relationship_type == "military_assignment"
                                     for x in self.aff.values()))

    def test_affiliations_stay_distinct_and_qualified(self):
        self.assertEqual((self.aff[P+"39-1"].relationship_type, self.aff[P+"39-2"].employer_name_status),
                         ("student", "unnamed"))
        self.assertTrue(self.aff["thomas-stonborough-opa-b920"].immediate_pre_oss)
        self.assertTrue(self.aff["thomas-stonborough-market-research-b920"].last_civilian_pre_service)
        self.assertTrue(all(not self.aff[P+k].immediate_pre_oss for k in ("10-1","20-1","27-1","30-1","39-1","39-2")))
        self.assertEqual(self.aff[P+"20-1"].claim_confidence, "medium")
        self.assertIsNone(self.aff[P+"10-1"].start_date)
