"""Publication boundaries for the two-page Box 569 recheck."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1305_box569_recheck import (
    CASES, CCNY, EZRA, IOWAN, MILDRED, OFFIN, OGLEVEE, OUT, THOMAS,
)


class Box569ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {}
        for a in cls.bundle.research_attempts:
            _, page, _, row = a.key.split("-")
            cls.attempts[int(page[1:]) * 100 + int(row)] = a
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}
        cls.claims = {c.affiliation_key:c for c in cls.bundle.claims}
        cls.sources = {s.key:s.stable_url for s in cls.bundle.sources}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[row].person_id]

    def test_covers_cohort_without_mutating_unrelated_positive_filings(self):
        self.assertEqual(CASES.keys(),self.attempts.keys())
        self.assertEqual(24,len(self.people))
        self.assertEqual(6,self.attempts[34737].attempt_number)
        self.assertNotIn(34739,self.attempts)  # Bjarne Oen retains published findings.
        self.assertNotIn(34812,self.attempts)  # Marbury Ogle: index says "possibly".
        self.assertEqual(Counter(medium=8),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in self.bundle.affiliations))

    def test_source_spelling_conflicts_and_nondiagnostic_periods_stay_open(self):
        for row in (34736,34738,34740,34743,34802,34803,34804,34805,34811,OGLEVEE):
            self.assertFalse(self.roles(row))
        for row in (34743,34804):
            self.assertEqual("conflicting",self.people[self.attempts[row].person_id].identity_status)
        self.assertIn("Lairo, not Lario",self.attempts[34811].rejection_reasons)
        self.assertIn("1948",self.attempts[34802].rejection_reasons)

    def test_offin_jobs_have_dates_and_citations_but_probable_identity(self):
        college,eagle = self.roles(OFFIN)
        self.assertEqual(("1933","1936","employment"),(college.start_date,college.end_date,college.relationship_type))
        self.assertEqual("Brooklyn Eagle",eagle.organization_name_as_found)
        for entry in (college,eagle):
            self.assertEqual(("probable","medium","publish_qualified"),
                             (entry.identity_confidence,entry.claim_confidence,entry.publication_status))
        support = {self.sources[s.source_key] for s in self.claims[eagle.key].sources if s.support_type=="supports"}
        self.assertEqual({CCNY,IOWAN},support)

    def test_identified_cards_do_not_create_employers_or_prove_oss_transfer(self):
        for row,org,day,occupation in (
            (THOMAS,"U.S. Army","1943-06-24","General office clerks"),
            (MILDRED,"Women's Army Auxiliary Corps","1943-03-05","Laboratory technicians and assistants"),
            (EZRA,"Enlisted Reserve Corps","1942-09-30","Electrical machinery and accessories manufacturing"),
        ):
            service,category = self.roles(row)
            self.assertEqual((org,day),(service.organization_name_as_found,service.start_date))
            self.assertEqual("temporal_relation_uncertain",service.pre_oss_temporal_basis)
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.employer_name_status)
            self.assertTrue(category.role_title.startswith(occupation))
        self.assertNotIn("radios",self.roles(EZRA)[1].role_title.lower())
