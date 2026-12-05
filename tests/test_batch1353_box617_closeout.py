"""Evidence and withholding guardrails for the 23 Box 617 filings."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1353_box617_closeout import (
    ARMY, EARLY, OUT, PRANDINI, PRANGE, PRASTALO, PRATER, PRENTICE, UNCERTAIN,
)


class Box617Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_whole_box_and_separate_name_pairs(self):
        self.assertEqual(set(range(9,32)),set(self.people))
        self.assertEqual(23,len(set(self.people.values())))
        self.assertEqual(Counter(high=5,medium=6),Counter(c.claim_confidence for c in self.bundle.claims))
        for row in (18,19,21,22,23,25,29):
            self.assertEqual([],self.roles(row))

    def test_last_civilian_usfs_role_is_not_immediate_oss_assignment(self):
        a=self.roles(PRATER)
        last=[r for r in a if r.last_civilian_pre_service]
        self.assertEqual(1,len(last))
        self.assertEqual(("Senior photographer","employment","1940","high"),
            (last[0].role_title,last[0].relationship_type,last[0].start_date,last[0].claim_confidence))
        self.assertFalse(any(r.immediate_pre_oss for r in a))
        self.assertEqual(1,len({r.organization_key for r in a if r.relationship_type=="employment"}))
        school=next(r for r in a if r.relationship_type=="student")
        self.assertEqual("University of California",school.organization_name_as_found)
        self.assertIsNone(school.city)

    def test_archive_code_is_not_a_named_civilian_employer(self):
        for row in (PRANDINI, PRANGE, PRATER):
            entry,category,*_=self.roles(row)
            self.assertEqual(ARMY[row][1],entry.start_date)
            self.assertEqual(UNCERTAIN if row==PRATER else EARLY,entry.pre_oss_temporal_basis)
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.employer_name_status)
            self.assertIn(ARMY[row][3],category.role_title)

    def test_praštalo_occ_only_and_no_ship_attribution(self):
        role,=self.roles(PRASTALO)
        self.assertEqual(("Sailor","publish_qualified"),(role.role_title,role.publication_status))
        self.assertIsNone(role.organization_key)
        self.assertIsNone(role.start_date)
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)

    def test_prentice_documents_candidate_but_does_not_publish_roles(self):
        a=next(a for a in self.bundle.research_attempts if a.person_id==self.people[PRENTICE])
        self.assertIn("Brookley",a.rejection_reasons)
        self.assertEqual([],self.roles(PRENTICE))
        profile=next(u for u in self.bundle.person_updates if u.person_id==a.person_id)
        self.assertEqual("unresolved",profile.identity_status)
