"""Box 707: historical institutions and genuine predecessor evidence."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1443_box707_closeout import CARDS, OUT, ROWS, roles


class Batch1443Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_twenty_filings_have_separate_attempts(self):
        self.assertEqual(set(ROWS),{(425,r) for r in range(36,47)}|{(426,r) for r in range(1,10)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),20)
        self.assertEqual(len(CARDS),7)

    def test_shore_and_shoop_roles_are_precise_but_not_immediate(self):
        shore, = (a for a in self.bundle.affiliations if a.key=="henry-shore-rca-b871")
        shoop, = (a for a in self.bundle.affiliations if a.key=="max-shoop-sullivan-cromwell-b871")
        self.assertEqual(shore.organization_name_as_found,"RCA Communications, Inc.")
        self.assertFalse(shore.immediate_pre_oss)
        self.assertTrue(shoop.last_civilian_pre_service)
        self.assertIsNone(shoop.end_date)

    def test_shpur_club_and_reserve_do_not_create_employment(self):
        intake,group,club = roles((426,1))
        self.assertEqual(intake["start"],"1942-08-13")
        self.assertEqual(group["kind"],"unknown")
        self.assertEqual(club["kind"],"professional_affiliation")
        self.assertIn("Reserve",roles((426,5))[0]["role"])
        self.assertEqual(roles((426,5))[1]["kind"],"student")

    def test_shrady_painting_and_student_roles_remain_separate(self):
        artist, = (a for a in self.bundle.affiliations if a.key=="frederick-shrady-self-employed-b872")
        self.assertEqual((artist.occupation,artist.relationship_type),("painter","unknown"))
        self.assertIsNone(artist.organization_key)
        self.assertFalse(artist.last_civilian_pre_service)
        self.assertEqual(sum(a["kind"]=="student" for a in roles((426,3))),5)
