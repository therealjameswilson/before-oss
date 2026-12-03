"""Verify the Box 599 filing boundaries, dated service and non-employer roles."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1335_box599_closeout import (
    CASES, CHESTER, CHESTER2, FRED, JSOA, JSPA, KENNETH, MARVIN, NORMAN, OUT, SPLIT,
)


class Box599CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[1][1:])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [r for r in self.bundle.affiliations if r.person_id==self.people[k]]

    def test_every_box_filing_but_no_index_neighbor_is_reviewed(self):
        self.assertEqual(29,len(set(self.people.values())))
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertNotIn(36517,self.people)
        self.assertNotIn(36605,self.people)
        self.assertEqual(Counter(requires_archival_review=20,needs_identity_review=4,needs_temporal_review=5),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_namesakes_conflicts_and_late_army_entry_do_not_publish_roles(self):
        self.assertNotEqual(self.people[JSPA],self.people[JSOA])
        self.assertNotEqual(self.people[CHESTER],self.people[CHESTER2])
        self.assertFalse(any(self.roles(k) for k in (FRED,SPLIT,JSPA,JSOA,CHESTER,CHESTER2,NORMAN)))

    def test_army_entry_is_separate_from_coded_civilian_work_and_later_transfer(self):
        army,occ=self.roles(KENNETH)
        self.assertEqual(("1940-12-23","high","documented_prewar"),
                         (army.start_date,army.claim_confidence,army.pre_oss_temporal_basis))
        self.assertEqual(("unknown","medium",None), (occ.relationship_type,occ.claim_confidence,occ.organization_key))
        for k in (36531,36532,MARVIN):
            reserve,_=self.roles(k)
            self.assertEqual("Enlisted Reserve Corps entry",reserve.role_title)
            self.assertEqual("temporal_relation_uncertain",reserve.pre_oss_temporal_basis)
        self.assertTrue(all(not r.immediate_pre_oss and not r.last_civilian_pre_service
                            and not r.employer_name_status for r in self.bundle.affiliations))
        self.assertEqual(Counter(high=1,medium=11),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
