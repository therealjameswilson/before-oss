import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1471_box735_closeout import OUT,P,ROWS,roles


class Box735ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affiliations={a.key:a for a in cls.bundle.affiliations}
        cls.claims={c.key:c for c in cls.bundle.claims}

    def test_all_box_rows_and_attempts_are_accounted_for(self):
        self.assertEqual(set(ROWS),{(442,r) for r in (27,28,29,*range(31,47))}|{(443,r) for r in (1,2,3,4,5,6,7,8,10,11,12,13,14)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),32)
        self.assertEqual(len(self.bundle.research_attempts),32)

    def test_fourth_page_citation_and_non_employer_student_role(self):
        source=next(s for s in self.bundle.sources if s.key==P+"cmu")
        self.assertIn("printed p. 4",source.locator)
        affiliation=self.affiliations["anonda-srivardhana-carnegie-tech-b905"]
        self.assertEqual(affiliation.relationship_type,"student")
        self.assertFalse(affiliation.last_civilian_pre_service)
        self.assertIsNone(affiliation.end_date)

    def test_srivicharn_thai_status_study_and_free_thai_commission_are_distinct(self):
        army,mit,graduate,free=roles((442,32))
        self.assertEqual((army["org"],mit["org"],graduate["org"],free["org"]),("thai","mit",None,"free"))
        self.assertEqual(free["start"],"1942-12")
        self.assertTrue(all(not r["immediate"] and not r["last"] for r in (army,mit,graduate,free)))

    def test_only_date_safe_cards_receive_prior_affiliations(self):
        self.assertEqual(roles((442,40)),[])
        self.assertEqual(roles((442,45)),[])
        self.assertEqual(roles((442,42)),[])
        intake,=roles((442,44))
        self.assertEqual(intake["start"],"1941-05-07")
        self.assertFalse(intake["immediate"])

    def test_wartime_cbs_work_and_exact_up_dates_remain_qualified(self):
        cbs,=roles((443,10))
        self.assertEqual(cbs["basis"],"temporal_relation_uncertain")
        self.assertFalse(cbs["last"] or cbs["immediate"])
        self.assertIsNone(self.affiliations["glen-stadler-united-press-b906"].end_date)
        self.assertIn("Alan Squires",self.claims["aaron-squires-deer-team-conflict-b905"].evidence_paraphrase)
