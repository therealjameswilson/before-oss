"""Box 708 evidence and checks against speculative entity merges."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1444_box708_closeout import CARDS, CONFLICTS, OUT, ROWS, roles


class Batch1444Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_every_filing_has_a_review_and_no_disputed_card_becomes_an_affiliation(self):
        self.assertEqual(set(ROWS),set(range(10,32)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),22)
        self.assertEqual(len(CARDS),5)
        self.assertTrue(all(not roles(r) for r in CONFLICTS))

    def test_suhling_transfer_is_visible_but_qualified_and_not_civilian_employment(self):
        evac, school = roles(19)
        self.assertEqual((evac["kind"],evac["grade"]),("military_assignment","medium"))
        self.assertTrue(evac["immediate"])
        self.assertFalse(evac["last"])
        self.assertEqual(school["kind"],"student")
        firm, = (r for r in self.bundle.affiliations if r.key=="william-suhling-company-b872")
        self.assertFalse(firm.immediate_pre_oss)

    def test_shynn_press_indexes_do_not_set_hire_dates(self):
        employer, = (r for r in self.bundle.affiliations if r.key=="doo-sik-shynn-new-korea-b873")
        self.assertEqual(employer.identity_confidence,"probable")
        self.assertIsNone(employer.end_date)
        self.assertIsNone(employer.start_date)
        self.assertFalse(roles(31))

    def test_shumate_without_a_usable_occupation_code_has_only_army_entry(self):
        intake, = roles(23)
        self.assertEqual(intake["start"],"1941-09-03")
        self.assertEqual(intake["kind"],"military_assignment")
