import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1486_box750_closeout import OUT, P


class Box750ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.attempts = {x.key: x for x in data.research_attempts}
        cls.aff = {x.key: x for x in data.affiliations}
        cls.claims = {x.key: x for x in data.claims}

    def pid(self, p, r):
        return self.attempts[P+f"p{p}-attempt-{r}"].person_id

    def test_frank_and_franz_index_rows_remain_separate(self):
        self.assertEqual(len(self.attempts),24)
        self.assertNotEqual(self.pid(450,44),self.pid(450,45))
        self.assertNotEqual(self.pid(451,1),self.pid(451,2))
        self.assertFalse(any(x.person_id==self.pid(450,44) for x in self.aff.values()))
        checked=self.aff[P+"p450-45-1"]
        self.assertEqual(checked.person_id,self.pid(450,45))
        self.assertEqual(checked.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertFalse(checked.immediate_pre_oss)
        for i in (1,2):
            self.assertEqual(self.aff[f"franz-stone-row{i}-opm-b921"].publication_status,"withheld_low_confidence")

    def test_kirk_context_does_not_become_employment(self):
        self.assertFalse(any(x.person_id==self.pid(451,9) for x in self.aff.values()))
        self.assertIn("Pan American Airways supplied research materials",self.claims["identity-kirk-stone-b921"].match_notes)
        self.assertIn("after the war",self.claims["identity-kirk-stone-b921"].match_notes)

    def test_architectural_partnerships_are_withheld_pending_identity(self):
        items={a.organization_name_as_found:a for a in self.aff.values() if a.person_id==self.pid(451,20)}
        self.assertEqual(len(items),2)
        self.assertEqual(items["Kastner & Stonorov"].start_date,"1934-03-01")
        self.assertTrue(all(a.publication_status=="withheld_low_confidence" and not a.immediate_pre_oss
                            and not a.last_civilian_pre_service for a in items.values()))
