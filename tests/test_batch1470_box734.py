import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1470_box734_closeout import OUT, P, ROWS, roles


class Box734ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}

    def test_complete_split_page_cohort_has_distinct_review_outcomes(self):
        self.assertEqual(set(ROWS),{(441,r) for r in (36,37,38,*range(40,47))}|{(442,r) for r in range(1,27)})
        attempts=self.bundle.research_attempts
        self.assertEqual(len(attempts),36)
        self.assertEqual(len({a.person_id for a in attempts}),36)
        self.assertIn("printed p. 441 row 40",next(a.query_text for a in attempts if a.key==P+"attempt-40"))
        self.assertEqual(roles((441,40)),[])  # Do not duplicate the existing intake on the shared profile.

    def test_allied_liaison_does_not_create_an_oss_hiring_event(self):
        self.assertFalse(self.affs["henry-sporborg-soe-b903"].immediate_pre_oss)
        earlier,=roles((441,46))
        self.assertEqual(earlier["org"],"mew")
        firm=self.affs["henry-sporborg-slaughter-may-b903"]
        self.assertTrue(firm.last_civilian_pre_service)
        self.assertEqual(firm.start_date,"1935")
        self.assertIsNone(firm.end_date)

    def test_commercial_fisheries_are_separate_named_earlier_roles(self):
        plant,marine,shark=roles((442,12))
        self.assertEqual([d["org"] for d in (plant,marine,shark)],["plant","marine","shark"])
        self.assertEqual(marine["start"],"1940")
        self.assertTrue(all(d["kind"]=="employment" and not d["immediate"] and not d["last"] for d in (plant,marine,shark)))

    def test_student_and_temporary_army_duty_are_not_civilian_jobs(self):
        self.assertTrue(all(a["kind"]=="student" for a in roles((442,6))))
        student,bonds=roles((442,14))
        self.assertEqual(student["kind"],"student")
        self.assertEqual(bonds["kind"],"military_assignment")
        self.assertIsNone(bonds["start"])
        self.assertTrue(self.affs["robert-springsteen-us-army-b904"].immediate_pre_oss)

    def test_reserve_and_occupation_conflicts_keep_evidence_boundaries(self):
        reserve,=roles((442,24))
        self.assertIn("activation not established",reserve["role"])
        self.assertFalse(reserve["immediate"])
        self.assertFalse(self.affs["rosario-squatrito-superior-die-b904"].last_civilian_pre_service)
        self.assertIsNone(self.affs["rosario-f-squatrito-occupation-b904"].end_date)
        self.assertEqual(roles((441,45)),[])
