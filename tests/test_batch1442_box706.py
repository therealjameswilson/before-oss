"""Box 706 history and checks against name- and date-based inference."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1442_box706_closeout import CARDS, OUT, ROWS, roles


class Batch1442Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_every_filing_has_its_own_review(self):
        self.assertEqual(set(ROWS),set(range(6,36)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),30)
        self.assertEqual(len(CARDS),6)

    def test_sholar_distinct_and_no_post_oss_intake_as_predecessor(self):
        self.assertEqual(roles(27)[0]["start"],"1943-07-02")
        self.assertFalse(roles(28))
        self.assertFalse(roles(22))
        civilian, = [a for a in self.bundle.affiliations if a.key=="herbert-sholar-air-staff-b871"]
        self.assertTrue(civilian.last_civilian_pre_service)
        self.assertFalse(civilian.immediate_pre_oss)
        self.assertEqual(sum(a.person_id==civilian.person_id for a in self.bundle.affiliations),2)

    def test_only_shire_trade_source_claims_winston_and_leaves_chronology_open(self):
        school, work = roles(15)
        self.assertEqual(school["kind"],"student")
        self.assertEqual((work["as_found"],work["grade"],work["basis"]),
                         ("Harry Winston","medium","temporal_relation_uncertain"))
        self.assertFalse(work["immediate"] or work["last"])
        self.assertIsNone(work["start"])
        self.assertIsNone(work["org"])

    def test_shiskin_education_and_government_work_are_separate(self):
        self.assertTrue(all(a["kind"]=="student" for a in roles(20)))
        wpb, = [a for a in self.bundle.affiliations if a.key=="shiskin-wpb-b870"]
        self.assertEqual(wpb.relationship_type,"government_assignment")
        self.assertFalse(wpb.immediate_pre_oss)
        self.assertIn("Reserve",roles(31)[0]["role"])
