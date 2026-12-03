"""Protect Box 602 employer, affiliation, and qualified identity distinctions."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1338_box602_closeout import (
    CASES, JACQUES, OUT, PFLAUM, PFLEEGER, PFLIEGER, PHANEUF, PHENIX, PHIEBIG, REG,
)


class Box602CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [r for r in self.bundle.affiliations if r.person_id==self.people[k]]

    def test_scope_and_identifiers(self):
        self.assertEqual(set(range(20,44)),set(CASES))
        self.assertEqual(set(CASES),self.people.keys())
        self.assertEqual(24,len(set(self.people.values())))
        self.assertFalse(any(self.roles(k) for k in (PHANEUF,29,JACQUES)))
        self.assertEqual(Counter(requires_archival_review=11,needs_temporal_review=6,needs_identity_review=3,
                                 documented_prewar_employer_found=3,verified_employer_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_pflaum_reuses_earlier_press_claim_without_assuming_formal_oss_transfer(self):
        up,times,fis=self.roles(PFLAUM)
        self.assertEqual(("irving-pflaum-united-press-b753","employment","high"),
                         (up.key,up.relationship_type,up.claim_confidence))
        self.assertEqual(("Chicago Times","Foreign editor","employment"),
                         (times.organization_name_as_found,times.role_title,times.relationship_type))
        self.assertEqual(("government_assignment",False),(fis.relationship_type,fis.immediate_pre_oss))
        self.assertIn("OWI",fis.research_notes)

    def test_phiebigs_statistical_post_is_named_employment_and_other_work_is_distinct(self):
        statistics,society,commissioned=self.roles(PHIEBIG)
        self.assertEqual(("employment","named","1933","1938",False),
                         (statistics.relationship_type,statistics.employer_name_status,statistics.start_date,
                          statistics.end_date,statistics.last_civilian_pre_service))
        self.assertEqual("professional_affiliation",society.relationship_type)
        self.assertEqual(("unknown",None),(commissioned.relationship_type,commissioned.organization_key))

    def test_board_newspaper_contributions_and_relief_are_not_employment(self):
        cotton,exchange=self.roles(PFLIEGER)
        press,=self.roles(REG)
        relief,defense,secretary=self.roles(PHENIX)
        self.assertTrue(all(r.relationship_type=="professional_affiliation" and not r.employer_name_status
                            for r in (cotton,exchange,press,relief,defense)))
        self.assertTrue(all(r.claim_confidence=="medium" and r.identity_confidence=="probable"
                            for r in (relief,defense,secretary)))
        self.assertEqual(("employment","unnamed",None),
                         (secretary.relationship_type,secretary.employer_name_status,secretary.organization_key))
        self.assertFalse(any(r.immediate_pre_oss for r in (cotton,exchange,press,relief,defense,secretary)))

    def test_grouped_occupations_remain_non_employer_evidence(self):
        army,occupation=self.roles(PFLEEGER)
        self.assertEqual("1942-08-06",army.start_date)
        self.assertEqual(("unknown",None),(occupation.relationship_type,occupation.organization_key))
        self.assertEqual(Counter(high=6,medium=17),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
