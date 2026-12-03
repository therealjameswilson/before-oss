"""Guard Box 581 accounting and the distinction between occupations and employers."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1317_box581_closeout import (
    CARTER, HIRAM, JACK, OUT, PAGET, PAJAK, PALANS, PALLESCKI, PREVIOUS, box_of,
)


class Box581CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={}
        for a in cls.bundle.research_attempts:
            _,page,_,row=a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)]=a
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[k].person_id]

    def test_closes_box_581_without_replaying_old_reviews(self):
        previous={k for k in PREVIOUS if 35501<=k<=35525}
        selected={k for k in self.attempts if box_of(k)==581}
        self.assertEqual((16,12),(len(selected),len(self.attempts)-len(selected)))
        self.assertFalse(selected&previous)
        self.assertEqual(set(range(35501,35526)),selected|previous)
        self.assertEqual(28,len(self.updates))

    def test_pamplin_occupation_is_not_a_civilian_employer(self):
        army,attorney=self.roles(JACK)
        self.assertEqual(("military_assignment","explicit_immediate",True),
                         (army.relationship_type,army.pre_oss_temporal_basis,army.immediate_pre_oss))
        self.assertEqual(("unknown","high",None,False),
                         (attorney.relationship_type,attorney.claim_confidence,attorney.organization_key,
                          attorney.last_civilian_pre_service))
        self.assertNotEqual(self.attempts[HIRAM].person_id,self.attempts[JACK].person_id)
        self.assertFalse(self.roles(HIRAM))

    def test_conflicted_or_unbridged_candidates_get_no_affiliation(self):
        for k in (PAGET,PAJAK,PALANS,CARTER):
            self.assertFalse(self.roles(k))
        self.assertIn("Jan Masłowski",self.attempts[PAJAK].research_notes)
        self.assertIsNone(self.updates[self.attempts[PAJAK].person_id].name_variants)

    def test_qualified_categories_do_not_infer_oil_work_or_employment(self):
        army,trade=self.roles(PALLESCKI)
        self.assertEqual(("1942-10-21","temporal_relation_uncertain"),
                         (army.start_date,army.pre_oss_temporal_basis))
        self.assertIn("Oilers of machinery",trade.role_title)
        self.assertIsNone(trade.organization_key)
        _,student=self.roles(35538)
        self.assertEqual(("student",None),(student.relationship_type,student.organization_key))
        self.assertFalse(any(a.relationship_type in {"employment","self_employment"} for a in self.bundle.affiliations))

    def test_reserve_entry_is_distinct_from_active_duty(self):
        for k in (35546,35608):
            army,=self.roles(k)
            self.assertIn("Reserve Corps entry",army.role_title)
            self.assertFalse(army.immediate_pre_oss)
        self.assertEqual(Counter(high=4,medium=14),Counter(c.claim_confidence for c in self.bundle.claims))
