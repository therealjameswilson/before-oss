"""Verify Box 584 review accounting and conservative publication decisions."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1320_box584_closeout import ART,NICK,OUT,PAPOUS,PAPURT,SILVIA


class Box584CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={}
        for a in cls.bundle.research_attempts:
            _,page,_,row=a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)]=a

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[k].person_id]

    def test_all_18_rows_in_two_pages(self):
        self.assertEqual({35645,35646}|set(range(35701,35717)),self.attempts.keys())

    def test_conflicts_and_postwar_name_candidate_are_not_adopted(self):
        for k in (SILVIA,ART,35702,35703):
            self.assertFalse(self.roles(k))
        self.assertNotEqual(self.attempts[35702].person_id,self.attempts[35703].person_id)
        p=self.attempts[PAPOUS].person_id
        update=next(u for u in self.bundle.person_updates if u.person_id==p)
        self.assertIsNone(update.name_variants)

    def test_papurt_degree_does_not_change_employment_category_or_sequence(self):
        degree,employer=self.roles(PAPURT)
        self.assertEqual(("student","1931","The Ohio State University"),
                         (degree.relationship_type,degree.end_date,degree.organization_name_as_found))
        self.assertEqual("maxwell-papurt-pride-judea-b733",employer.key)
        self.assertFalse(employer.immediate_pre_oss or employer.last_civilian_pre_service)

    def test_morris_school_and_unattributed_student_record_do_not_infer_jobs(self):
        pappas,=self.roles(NICK)
        _,papucci=self.roles(35713)
        self.assertEqual(("student","Morris High School","medium"),
                         (pappas.relationship_type,pappas.organization_name_as_found,pappas.claim_confidence))
        self.assertEqual(("student",None),(papucci.relationship_type,papucci.organization_key))

    def test_new_claim_confidence_and_six_enlistment_records(self):
        self.assertEqual(Counter(high=2,medium=12),Counter(c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1320-")))
        self.assertEqual(6,sum(a.relationship_type=="military_assignment" for a in self.bundle.affiliations))
