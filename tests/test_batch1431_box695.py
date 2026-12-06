"""Regression checks for documented pathways and unmerged Box 695 filings."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1431_box695_closeout import OUT, ROWS, roles


class Batch1431Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_every_filing_is_reviewed_once_and_collisions_are_not_promoted(self):
        self.assertEqual(set(ROWS), {(418,n) for n in range(39,47)} | {(419,n) for n in range(1,26)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 33)
        self.assertEqual(len(roles((418,43))), 2)
        for pos in ((418,44),(419,7),(419,8),(419,12),(419,15),(419,21),(419,22)):
            self.assertFalse(roles(pos), pos)

    def test_selz_has_a_named_civilian_job_and_separate_military_predecessor(self):
        selz = [a for a in self.bundle.affiliations if a.key.startswith("b1431-box695-p419-25-")]
        self.assertEqual(len(selz),4)
        prior, = [a for a in selz if a.immediate_pre_oss]
        last, = [a for a in selz if a.last_civilian_pre_service]
        self.assertEqual(prior.relationship_type,"military_assignment")
        self.assertEqual(last.employer_name_status,"named")
        self.assertEqual(last.organization_name_as_found,"Rheingold Brewery")
        self.assertIsNone(last.end_date)
        self.assertEqual(sum(a.relationship_type=="student" for a in selz),2)

    def test_seierstad_ship_and_administrator_do_not_establish_a_legal_employer(self):
        last, = [a for a in self.bundle.affiliations
                 if a.key.startswith("b1431-box695-p418-40-") and a.last_civilian_pre_service]
        self.assertEqual((last.end_date,last.employer_name_status,last.immediate_pre_oss),("1943-04-30","unnamed",False))
        self.assertIn("M/T New Zealand",last.organization_name_as_found)
        self.assertIn("employment contract",last.research_notes)
        seiferheld, = [a for a in self.bundle.affiliations if a.key.startswith("b1431-box695-p418-41-")]
        self.assertEqual((seiferheld.role_title,seiferheld.relationship_type),("Treasurer","professional_affiliation"))
        self.assertFalse(seiferheld.last_civilian_pre_service)
