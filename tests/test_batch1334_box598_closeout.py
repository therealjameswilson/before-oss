"""Protect the Box 598 scope and the distinction between a job and a code."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1334_box598_closeout import CASES, FRED, GEORGE, OUT, PERUSEK, PERUTZ, PERZ


class Box598CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[1][1:])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [r for r in self.bundle.affiliations if r.person_id==self.people[k]]

    def test_exact_box_coverage(self):
        self.assertEqual(set(CASES),self.people.keys())
        self.assertEqual(33,len(set(self.people.values())))
        self.assertNotIn(36516,self.people)
        self.assertNotIn(36518,self.people)
        self.assertEqual(Counter(requires_archival_review=21,needs_temporal_review=10,needs_identity_review=2),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_no_twin_or_conflicting_card_is_assigned(self):
        for k in (PERUSEK,PERZ,FRED):
            self.assertEqual([],self.roles(k))
        self.assertEqual("conflicting",next(u.identity_status for u in self.bundle.person_updates
                                            if u.person_id==self.people[PERZ]))

    def test_earlier_army_service_not_immediate_transfer(self):
        army,clerks=self.roles(GEORGE)
        self.assertEqual(("george-petemezas-us-army-b749","1941-03-24","high","documented_prewar"),
                         (army.key,army.start_date,army.claim_confidence,army.pre_oss_temporal_basis))
        self.assertFalse(army.immediate_pre_oss)
        self.assertEqual(("unknown",None), (clerks.relationship_type,clerks.organization_key))
        self.assertFalse(clerks.last_civilian_pre_service)
        ordnance,=self.roles(PERUTZ)
        self.assertEqual(("military_assignment","1943-03-29","medium","temporal_relation_uncertain"),
                         (ordnance.relationship_type,ordnance.start_date,ordnance.claim_confidence,
                          ordnance.pre_oss_temporal_basis))
        self.assertFalse(ordnance.immediate_pre_oss)

    def test_grouped_occupations_are_not_employers(self):
        roles=[r for r in self.bundle.affiliations if r.relationship_type=="unknown"]
        self.assertEqual(8,len(roles))
        self.assertTrue(all(not r.organization_key and not r.employer_name_status and not r.last_civilian_pre_service
                            and r.claim_confidence=="medium" for r in roles))
        self.assertEqual(Counter(high=1,medium=18),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
