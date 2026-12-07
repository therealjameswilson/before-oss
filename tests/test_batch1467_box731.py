import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1467_box731_closeout import OUT, P, ROWS, roles


class Box731ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}
        cls.claims={c.key:c for c in cls.bundle.claims}

    def test_review_each_index_filing_without_merging_the_lieutenant(self):
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),29)
        self.assertEqual({a.key for a in self.bundle.research_attempts},
                         {f"{P}{p}-attempt-{r}" for p,rows in ROWS.items() for r in rows})
        self.assertEqual(ROWS[440][7][0],ROWS[440][8][0])
        self.assertNotIn(27,ROWS[440])

    def test_separate_research_award_and_two_academic_ranks(self):
        fellowship,assistant,chair,immediate=roles((440,20))
        faculty=self.affs["ephraim-speiser-penn-b900"]
        self.assertEqual((fellowship["start"],fellowship["kind"]),("1926","professional_affiliation"))
        self.assertEqual((assistant["start"],assistant["end"],faculty.start_date),("1928","1931","1931"))
        self.assertIsNone(chair["start"])
        self.assertTrue(faculty.last_civilian_pre_service)
        self.assertFalse(faculty.immediate_pre_oss)
        self.assertEqual((immediate["grade"],immediate["immediate"]),("medium",True))
        self.assertEqual(self.claims["immediate-ephraim-speiser-penn-b900"].affiliation_key,P+"440-20-4")

    def test_distillery_is_qualified_and_never_a_student_employer_inference(self):
        army,job=roles((440,10))
        school=self.affs["robert-d-spaur-occupation-b900"]
        self.assertEqual(army["start"],"1943-02-05")
        self.assertEqual((job["org"],job["grade"],job["last"]),("green-river","medium",False))
        self.assertEqual(school.relationship_type,"student")
        self.assertIsNone(school.organization_key)
        self.assertIsNone(school.end_date)

    def test_reserve_and_conflicts_do_not_get_inferred_duty_dates(self):
        reserve,=roles((440,15))
        self.assertIn("activation not established",reserve["role"])
        self.assertFalse(reserve["immediate"])
        self.assertFalse(roles((439,38)) or roles((440,18)) or roles((440,26)))
