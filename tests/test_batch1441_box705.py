"""Box 705 review invariants and evidence boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1441_box705_closeout import CARDS, CONFLICTS, OUT, ROWS, roles


class Batch1441Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_20_filings_and_two_conflicts_have_separate_reviews(self):
        self.assertEqual(set(ROWS),{(424,r) for r in range(32,47)}|{(425,r) for r in range(1,6)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),20)
        self.assertEqual(len(CARDS),7)
        self.assertTrue(all(not roles(pos) for pos in CONFLICTS))

    def test_shibutani_research_is_separate_from_education_and_oss(self):
        research, = (a for a in self.bundle.affiliations if a.key=="shibutani-jers-b869")
        school, = (a for a in self.bundle.affiliations if a.key=="shibutani-uc-berkeley-student-b869")
        claim, = (c for c in self.bundle.claims if c.key=="last-civilian-shibutani-jers-b869")
        self.assertEqual((research.relationship_type,school.relationship_type),("employment","student"))
        self.assertFalse(research.immediate_pre_oss)
        self.assertEqual(school.end_date,"1942-05")
        self.assertTrue(any(s.source_key.endswith("jers-sep") for s in claim.sources))

    def test_shils_has_unnamed_social_work_and_last_civilian_academic_job(self):
        school,work,leave = roles((424,44))
        self.assertEqual(school["kind"],"student")
        self.assertEqual(work["field"],"unnamed")
        self.assertEqual((leave["kind"],leave["basis"]),("government_assignment","temporal_relation_uncertain"))
        chicago, = (a for a in self.bundle.affiliations if a.key=="edward-shils-university-chicago")
        self.assertTrue(chicago.last_civilian_pre_service)
        self.assertFalse(chicago.immediate_pre_oss)

    def test_studio_engagement_does_not_end_rca_employment(self):
        rca, = (a for a in self.bundle.affiliations if a.key=="shilzony-rca-b869")
        fox, = (a for a in self.bundle.affiliations if a.key=="shilzony-fox-b869")
        self.assertIsNone(rca.end_date)
        self.assertEqual(fox.relationship_type,"professional_affiliation")
