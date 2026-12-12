"""Check that Box 834's evidence does not overstate identity or sequence."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1571_box834_closeout import DUP, OUT, P, ROWS


class Box834EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={int(a.key.rsplit("-",1)[1]):a for a in b.research_attempts}
        cls.updates={p.person_id:p for p in b.person_updates}
        cls.aff={a.key:a for a in b.affiliations}
        cls.claim={c.key:c for c in b.claims}

    def test_all_printed_filings_get_individual_outcomes(self):
        self.assertEqual(set(self.attempts),set(ROWS))
        self.assertEqual(len(self.updates),22)
        self.assertEqual({r:a.attempt_number for r,a in self.attempts.items()},
                         {r:4 if r==12 else 2 for r in ROWS})

    def test_bennett_is_civilian_and_coi_is_immediate(self):
        bennett=self.aff["thomas-whitney-bennett-b1012"]
        coi=self.aff[P+"15-1"]
        self.assertEqual((bennett.organization_name_as_found,bennett.city),("Bennett Junior College","Millbrook"))
        self.assertTrue(bennett.last_civilian_pre_service)
        self.assertFalse(bennett.immediate_pre_oss)
        self.assertTrue(coi.immediate_pre_oss)
        self.assertEqual(coi.relationship_type,"government_assignment")
        self.assertFalse(coi.last_civilian_pre_service)
        self.assertEqual(self.claim["immediate-thomas-whitney-bennett-b1012"].affiliation_key,coi.key)
        self.assertEqual(self.aff[P+"15-2"].relationship_type,"student")

    def test_ranked_and_unranked_whitney_remain_separate(self):
        ranked=self.attempts[13].person_id
        unranked=self.attempts[14].person_id
        self.assertNotEqual(ranked,unranked)
        self.assertEqual({self.updates[p].possible_duplicate_group for p in (ranked,unranked)},{DUP})
        self.assertEqual(self.updates[ranked].identity_status,"probable")
        self.assertFalse(any(a.person_id==ranked for a in self.aff.values()))
        self.assertEqual(self.aff[P+"14-1"].relationship_type,"military_assignment")
        self.assertTrue(self.aff[P+"14-2"].last_civilian_pre_service)

    def test_unknown_job_order_and_observation_dates_stay_unset(self):
        self.assertFalse(self.aff["george-whittinghill-state-b1012"].last_civilian_pre_service)
        self.assertFalse(self.aff[P+"23-1"].last_civilian_pre_service)
        self.assertIsNone(self.aff[P+"23-1"].end_date)
        self.assertEqual(self.aff["robert-whittinghill-private-school-b1012"].employer_name_status,"unnamed")
        for key in ("robert-whittinghill-private-school-b1012","robert-whittinghill-time-b1012"):
            self.assertIsNone(self.aff[key].end_date)
            self.assertFalse(self.aff[key].last_civilian_pre_service)
        occupations=[a for a in self.aff.values() if "army-occupation" in a.key]
        self.assertEqual(len(occupations),6)
        for aff in occupations:
            self.assertIsNone(aff.end_date)
            self.assertIsNone(aff.organization_key)
            self.assertFalse(aff.last_civilian_pre_service)


if __name__=="__main__":
    unittest.main()
