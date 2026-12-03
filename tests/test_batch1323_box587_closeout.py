"""Verify Box 587 row coverage, protected comparisons and confidence policy."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1323_box587_closeout import OUT, PARRISH, PARSEN, PASHCOW


class Box587CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = OUT.read_text(encoding="utf-8")
        cls.bundle = EvidenceBundle.model_validate_json(cls.raw)
        cls.people_by_row = {}
        for attempt in cls.bundle.research_attempts:
            _, p, _, r = attempt.key.split("-")
            cls.people_by_row[int(p[1:])*100+int(r)] = attempt.person_id

    def roles(self, k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people_by_row[k]]

    def test_all_rows_include_separately_routed_pashcow(self):
        self.assertEqual(set(range(35814,35846)) | {PASHCOW}, self.people_by_row.keys())
        self.assertEqual(33, len(set(self.people_by_row.values())))
        self.assertEqual({"Cooks outside private households (Army civilian category)", "U.S. Army enlistment"},
                         {r.role_title for r in self.roles(PASHCOW)})

    def test_parrish_employment_is_qualified_earlier_not_last_or_immediate(self):
        employer, acting = self.roles(PARRISH)
        self.assertEqual(("RKO","employment","medium","publish_qualified","1933"),
                         (employer.organization_name_as_found,employer.relationship_type,employer.claim_confidence,
                          employer.publication_status,employer.start_date))
        self.assertEqual("unknown", acting.relationship_type)
        self.assertIsNone(acting.organization_key)
        self.assertFalse(any(x.immediate_pre_oss or x.last_civilian_pre_service for x in self.roles(PARRISH)))
        claim=next(c for c in self.bundle.claims if c.affiliation_key==employer.key)
        self.assertIn(("b1323-p358-afi","context_only"),{(x.source_key,x.support_type) for x in claim.sources})

    def test_different_names_do_not_receive_dates_or_occupations(self):
        for k in (35817,35821,35827,35836):
            self.assertFalse(self.roles(k))
        for date in ("1940-03-07","1941-05-31","1941-11-07","1943-06-15","1943-06-16"):
            self.assertNotIn(date,self.raw)

    def test_reserve_entry_does_not_identify_civilian_employer(self):
        army, work=self.roles(PARSEN)
        self.assertEqual(("Army Enlisted Reserve Corps entry","1942-10-20","temporal_relation_uncertain"),
                         (army.role_title,army.start_date,army.pre_oss_temporal_basis))
        self.assertEqual(("Electricians (Army civilian category)","unknown",None),
                         (work.role_title,work.relationship_type,work.organization_key))
        self.assertFalse(work.last_civilian_pre_service)

    def test_new_claim_counts_and_eligibility(self):
        self.assertEqual(Counter(medium=21, high=1),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertEqual(10,sum(a.relationship_type=="military_assignment" for a in self.bundle.affiliations))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
