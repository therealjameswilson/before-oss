import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1472_box736_closeout import OUT,P,ROWS,roles


class Box736ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}

    def test_all_24_filings_including_outlying_strait(self):
        self.assertEqual(set(ROWS),{(443,r) for r in (9,*range(15,37))}|{(452,4)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),24)
        outlier=next(a for a in self.bundle.research_attempts if a.key==P+"attempt-4")
        self.assertIn("printed p. 452 row 4",outlier.query_text)

    def test_demetrius_civilian_coi_record_is_not_a_1941_oss_appointment(self):
        coi,=roles((443,25))
        self.assertEqual(coi["org"],"coi")
        self.assertEqual(coi["start"],"1941-12")
        self.assertEqual(coi["basis"],"strongly_date_bounded")
        self.assertTrue(coi["immediate"])
        self.assertFalse(coi["last"])

    def test_susan_has_two_separate_documented_posts_and_no_guessed_date(self):
        war,see=roles((443,26))
        self.assertEqual([x["org"] for x in [war,see]],["war","see"])
        self.assertEqual(see["role"],"Cartographer")
        self.assertNotIn("Cartographer",war["role"])
        self.assertTrue(all(not x["start"] and not x["end"] and not x["immediate"] for x in [war,see]))
        self.assertEqual(ROWS[(443,26)][2],"high_confidence")

    def test_stallings_certificate_strengthens_match_not_transfer_date(self):
        mgm=self.affs["laurence-stallings-mgm-b906"]
        self.assertEqual(mgm.identity_confidence,"high_confidence")
        self.assertEqual(mgm.claim_confidence,"high")
        self.assertTrue(mgm.last_civilian_pre_service)
        self.assertIsNone(mgm.end_date)
        self.assertTrue(all(not r["immediate"] for r in roles((443,20))))

    def test_reserve_and_initial_conflict_safeguards(self):
        reserve,=roles((443,19))
        self.assertIn("activation unknown",reserve["role"])
        self.assertFalse(reserve["immediate"])
        self.assertEqual(roles((443,24)),[])
