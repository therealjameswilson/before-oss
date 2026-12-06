"""Restore named earlier appointments without turning leads or study into employment."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1450_box714_closeout import (
    CARDS, DEURELL, LEE, OUT, PERCY, RONALD, ROWS, SINAI, WENDEL, roles,
)


class Batch1450Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_each_box_filing_has_a_saved_attempt(self):
        self.assertEqual(len(ROWS),27)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),27)
        self.assertEqual(len(CARDS),8)

    def test_moma_project_is_a_documented_non_employer_role(self):
        exhibition, = roles(LEE)
        self.assertEqual(exhibition["kind"],"professional_affiliation")
        self.assertEqual(exhibition["support"],("moma-1933","moma-1934"))
        self.assertFalse(exhibition["immediate"])

    def test_sinai_professorship_does_not_absorb_the_instructor_years(self):
        sanitation, officer, junior = roles(SINAI)
        self.assertEqual((sanitation["start"],officer["start"],junior["start"]),("1916","1921","1924"))
        self.assertEqual(sanitation["org"],officer["org"])
        professorship, = (a for a in self.bundle.affiliations if a.key=="nathan-sinai-michigan-b879")
        self.assertEqual(professorship.start_date,"1932")
        self.assertFalse(professorship.immediate_pre_oss)
        self.assertFalse(professorship.last_civilian_pre_service)

    def test_wendel_alternate_spelling_supports_study_not_a_civilian_employer(self):
        depauw,northwestern,army,group = roles(WENDEL)
        self.assertEqual(ROWS[WENDEL][0],"Wendel K. Simpson")
        self.assertEqual((depauw["kind"],northwestern["kind"]),("student","student"))
        self.assertEqual(army["start"],"1943-02-24")
        self.assertEqual(group["role"],"Lawyers and judges")
        self.assertIsNone(group["org"])
        resolution, = (u for u in self.bundle.person_updates if u.person_id=="a24bab42-d9b3-57e0-a0bc-3e947cbcda67")
        self.assertIn("Wendell K. Simpson",resolution.name_variants)

    def test_post_oss_cards_do_not_supply_earlier_duties(self):
        self.assertFalse(roles(DEURELL))
        self.assertFalse(roles(PERCY))

    def test_ronald_retains_two_sources_without_dating_a_continuous_troop_posting(self):
        occupation, = roles(RONALD)
        self.assertEqual(occupation["role"],"Insurance salesmen")
        troop, = (a for a in self.bundle.affiliations if a.key=="ronald-simpson-101st-cavalry-b879")
        self.assertIsNone(troop.start_date)
        self.assertIsNone(troop.end_date)
        conflict, = (c for c in self.bundle.claims if c.key.endswith("ronald-entry-dates"))
        self.assertEqual(conflict.publication_status,"conflicting")
        self.assertIn("January 27, 1941",conflict.evidence_paraphrase)
        self.assertIn("October 8, 1940",conflict.evidence_paraphrase)
