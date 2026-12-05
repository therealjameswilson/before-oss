"""Ensure that published early history does not collapse distinct Box 606 filings."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1342_box606_closeout import (
    CASES, ED1, ED2, JOHN, OUT, PILLOIS, PINKNEY, PIOTROWSKI, PIPP,
)


class Box606CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[1][1:])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def test_all_printed_rows_have_review_outcomes_and_cited_claims(self):
        self.assertEqual(set(CASES),self.people.keys())
        self.assertEqual(37,len(set(self.people.values())))
        self.assertEqual(Counter(high=4,medium=28),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))

    def test_zoned_mission_placements_not_inferred_employers(self):
        darjeeling,yangkow,board=self.roles(JOHN)
        self.assertEqual(("1944-08",True,"strongly_date_bounded"),
                         (darjeeling.start_date,darjeeling.immediate_pre_oss,darjeeling.pre_oss_temporal_basis))
        self.assertTrue(all(role.relationship_type=="professional_affiliation" and role.employer_name_status is None
                            for role in (darjeeling,yangkow,board)))

    def test_duplicated_edward_f_pilley_rows_do_not_gain_named_employer(self):
        self.assertNotEqual(self.people[ED1],self.people[ED2])
        self.assertFalse(self.roles(ED1) or self.roles(ED2))
        self.assertFalse(self.roles(PIPP))

    def test_gendarme_and_polish_army_do_not_get_inferred_transfer_dates(self):
        resistance,gendarme=self.roles(PILLOIS)
        soldier,=self.roles(PIOTROWSKI)
        self.assertEqual("professional_affiliation",resistance.relationship_type)
        for role in (gendarme,soldier):
            self.assertEqual(("military_assignment","medium","temporal_relation_uncertain",False),
                             (role.relationship_type,role.claim_confidence,role.pre_oss_temporal_basis,role.immediate_pre_oss))

    def test_student_codes_and_candidate_college_leave_employer_empty(self):
        for role in (self.roles(36938)[1],self.roles(37024)[1],self.roles(PINKNEY)[0]):
            self.assertEqual("student",role.relationship_type)
            self.assertIsNone(role.employer_name_status)
        self.assertIsNone(self.roles(36938)[1].organization_key)
        self.assertEqual("probable",self.roles(PINKNEY)[0].identity_confidence)
