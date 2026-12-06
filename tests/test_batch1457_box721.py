import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1457_box721_closeout import OUT, P, ROWS, roles


class Box721ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_all_33_filings_have_distinct_documented_attempts(self):
        attempts = self.b.research_attempts
        self.assertEqual({a.key for a in attempts}, {f"{P}p{g}-attempt-{r}" for g,r in ROWS})
        self.assertEqual(len({a.person_id for a in attempts}),33)
        self.assertTrue(all(a.completed_at and a.outcome=="source_reviewed" for a in attempts))
        self.assertNotIn(f"{P}p433-attempt-26",{a.key for a in attempts})

    def test_earlier_education_and_commission_are_not_an_employer_or_transfer(self):
        school, commission=roles(433,3)
        self.assertEqual(school["kind"],"student")
        self.assertEqual(commission["kind"],"military_assignment")
        self.assertEqual(commission["start"],"1941-06-11")
        self.assertFalse(commission["immediate"] or school["last"])
        self.assertEqual(ROWS[(433,3)][2],"confirmed")

    def test_three_edward_r_smiths_remain_distinct_and_foreman_claim_is_withheld(self):
        attempts={a.key:a.person_id for a in self.b.research_attempts}
        self.assertEqual(len({attempts[f"{P}p433-attempt-{r}"] for r in (29,30,31)}),3)
        career, = (a for a in self.b.affiliations if a.key=="edward-r-smith-occupation-b887")
        self.assertEqual(career.publication_status,"withheld_low_confidence")
        self.assertEqual(career.person_id,attempts[P+"p433-attempt-30"])
        self.assertTrue(all(not roles(433,r) for r in (29,30,31)))

    def test_reserve_entries_are_not_activation_and_1946_is_not_pre_oss(self):
        self.assertIn("Reserve Corps",roles(433,5)[0]["role"])
        self.assertEqual(roles(433,18),[])
        self.assertEqual(roles(433,16),[])
        self.assertEqual(roles(433,28),[])
