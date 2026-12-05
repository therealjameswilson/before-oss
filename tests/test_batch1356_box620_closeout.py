"""Box 620 chronology, ambiguous cards, and affiliation guardrails."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1356_box620_closeout import (
    ARMY, EARLY, ED, ED_ARMY, NANCY, NANCY_SAO, OUT, PRIDE, PRIEVE, PRIFTI, RAFORD, ROBERT, UNCERTAIN, WAYNE,
)


class Box620Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_scope_excludes_neighboring_box_619_filing(self):
        self.assertEqual({*range(37729,37733),*range(37734,37747),37801},set(self.people))
        self.assertEqual(18,len(set(self.people.values())))
        self.assertEqual(Counter(confirmed=1,high=3,medium=13),
                         Counter(c.claim_confidence for c in self.bundle.claims))

    def test_edgar_army_role_is_reclassified_and_coi_is_documented(self):
        roles=self.roles(ED)
        old=next(a for a in roles if a.key==ED_ARMY)
        self.assertFalse(old.immediate_pre_oss)
        self.assertEqual("other_pre_oss_affiliation",
                         next(c.claim_type for c in self.bundle.claims if c.affiliation_key==ED_ARMY))
        self.assertEqual(1,sum(a.relationship_type=="government_assignment" for a in roles))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
        schools={a.organization_name_as_found for a in roles if a.relationship_type=="student"}
        self.assertEqual({"University of Tulsa","University of Oklahoma"},schools)

    def test_nancy_retains_verified_employer_without_exact_endpoints(self):
        old=next(a for a in self.roles(NANCY) if a.key==NANCY_SAO)
        self.assertTrue(old.immediate_pre_oss and old.last_civilian_pre_service)
        self.assertIn("1941",old.date_precision)
        self.assertIsNone(old.start_date)
        self.assertIsNone(old.end_date)
        school=next(a for a in self.roles(NANCY) if a.relationship_type=="student")
        self.assertEqual(("Sweet Briar College","1938"),(school.organization_name_as_found,school.end_date))

    def test_postdissolution_and_conflicting_cards_are_not_affiliations(self):
        for row in (RAFORD,WAYNE,PRIDE,PRIFTI):
            self.assertEqual([],self.roles(row))
        for row,(_,day,_,label,_) in ARMY.items():
            entry,group,*_=self.roles(row)
            self.assertEqual(day,entry.start_date)
            self.assertEqual(EARLY if row==ROBERT else UNCERTAIN,entry.pre_oss_temporal_basis)
            self.assertIn(label,group.role_title)
            self.assertIsNone(group.organization_key)

    def test_prieve_law_school_is_not_employment(self):
        roles=self.roles(PRIEVE)
        student=next(a for a in roles if a.relationship_type=="student")
        self.assertEqual(("University of Wisconsin Law School","1941"),(student.organization_name_as_found,student.end_date))
        self.assertFalse(any(a.relationship_type=="employment" for a in roles))
