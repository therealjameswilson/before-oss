"""Verify Box 687's employment findings and source and identity boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1423_box687_closeout import CARDS, CODES, NOTES, OUT, ROWS, roles


class Batch1423Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_cohort_and_parallel_filings_preserved(self):
        self.assertEqual(set(ROWS),{(414,r) for r in range(28,47)}|{(415,r) for r in range(1,7)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),25)
        self.assertEqual(NOTES,{(414,29):"Schonae",(414,38):"French",(414,40):"French"})
        for pos in ((414,29),(414,30),(414,31),(414,36),(414,41),(415,4),(415,5)):
            self.assertFalse(roles(*pos))

    def test_source_specific_conflict_and_postwar_cards_do_not_become_affiliations(self):
        self.assertEqual((len(CARDS),len(CODES)),(8,5))
        self.assertEqual(ROWS[(414,37)][4:6],("conflicting","conflicting_sources"))
        for pos in ((414,37),(414,43),(415,3)):
            self.assertFalse(roles(*pos))
        for pos in CODES:
            entry,occupation=roles(*pos)
            self.assertFalse(entry["immediate"])
            self.assertEqual((occupation["kind"],occupation["org"],occupation["grade"]),("unknown",None,"medium"))

    def test_harvard_teaching_is_separate_from_degree_and_transfer(self):
        teaching,undergrad=roles(414,35)
        self.assertEqual((teaching["kind"],teaching["org"],teaching["field"]),("employment","harvard","named"))
        self.assertFalse(teaching["immediate"] or teaching["last"])
        self.assertIn("haskins",teaching["support"])
        self.assertEqual((undergrad["kind"],undergrad["org"],undergrad["end"]),("student","columbia","1936"))
        self.assertEqual(ROWS[(414,35)][5],"documented_prewar_employer_found")

    def test_wine_writing_and_colonial_study_are_not_employer_inferences(self):
        contributor,=roles(414,33)
        self.assertEqual(contributor["kind"],"professional_affiliation")
        self.assertFalse(contributor["immediate"] or contributor["last"])
        company,=(a for a in self.bundle.affiliations if a.key=="frank-schoonmaker-company-b849")
        self.assertEqual(company.relationship_type,"self_employment")
        self.assertTrue(company.last_civilian_pre_service and company.immediate_pre_oss)
        utrecht,=roles(414,42)
        self.assertEqual((utrecht["kind"],utrecht["start"]),("student","1939"))
