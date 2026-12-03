"""Protect Box 597 name resolutions and unnamed occupation evidence."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1333_box597_closeout import CASES, FRANCIS, HAROLD, HART, OUT


class Box597CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def test_every_filing_gets_a_separate_review(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(19,len(set(self.people.values())))
        self.assertEqual(Counter(requires_archival_review=11,needs_temporal_review=5,
                                 conflicting_sources=2,occupation_only_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_francis_prior_roles_do_not_infer_named_employer_or_immediate_post(self):
        army,knit,hat,journal=self.roles(FRANCIS)
        self.assertEqual(("military_assignment","1941-05-09",False),
                         (army.relationship_type,army.start_date,army.immediate_pre_oss))
        self.assertEqual(("unknown","medium",None),(knit.relationship_type,knit.claim_confidence,knit.organization_key))
        self.assertEqual(("employment","unnamed","medium",None),
                         (hat.relationship_type,hat.employer_name_status,hat.claim_confidence,hat.organization_key))
        self.assertEqual(("unknown","medium",None),(journal.relationship_type,journal.claim_confidence,journal.organization_key))
        claim,=[c for c in self.bundle.claims if c.affiliation_key==knit.key]
        self.assertEqual(("occupation-francis-perry-knit-goods-b747","occupation"),(claim.key,claim.claim_type))

    def test_hart_committee_participation_is_not_a_paid_appointment(self):
        role,=self.roles(HART)
        self.assertEqual(("professional_affiliation","medium",None,None,False),
                         (role.relationship_type,role.claim_confidence,role.organization_key,
                          role.employer_name_status,role.immediate_pre_oss))

    def test_reserve_dates_and_conflicting_names_are_conservative(self):
        for k in (HAROLD,29):
            reserve,_=self.roles(k)
            self.assertEqual("Enlisted Reserve Corps entry",reserve.role_title)
            self.assertFalse(reserve.immediate_pre_oss)
        self.assertFalse(any(self.roles(k) for k in (19,20,26,27,30,33)))

    def test_all_claims_are_cited(self):
        self.assertEqual(Counter(high=1,medium=11),Counter(
            c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1333-")))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
