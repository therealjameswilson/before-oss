import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1468_box732_closeout import OUT, P, ROWS, roles


class Box732ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}
        cls.claims={c.key:c for c in cls.bundle.claims}

    def test_every_box_filing_has_its_own_attempt_and_keeps_adjacent_overlap(self):
        attempts=self.bundle.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}),23)
        self.assertEqual({a.key for a in attempts},{f"{P}attempt-{r}" for r in ROWS})
        self.assertNotIn(26,ROWS)
        self.assertEqual(next(a for a in attempts if a.key==P+"attempt-27").attempt_number,3)

    def test_speraber_practice_and_wartime_assignments_are_separate(self):
        _,regiment,hospital,practice=roles(40)
        self.assertEqual((regiment["start"],regiment["end"]),("1914-08","1916-09"))
        self.assertEqual((hospital["start"],hospital["end"]),("1918-07","1919-01"))
        self.assertEqual((practice["kind"],practice["last"],practice["immediate"]),("self_employment",True,False))
        resumed=self.affs["edmond-speraber-medical-practice-b901"]
        self.assertFalse(resumed.immediate_pre_oss or resumed.last_civilian_pre_service)
        self.assertIsNone(resumed.start_date)
        self.assertEqual(self.claims["last-civilian-edmond-speraber-b901"].affiliation_key,P+"40-4")

    def test_sperling_fieldwork_and_desk_date_do_not_become_employment_dates(self):
        excavation,committee,immediate=roles(46)
        self.assertEqual((excavation["kind"],committee["kind"]),("professional_affiliation",)*2)
        work=self.affs["jerome-sperling-yale-b901"]
        self.assertTrue(work.last_civilian_pre_service)
        self.assertFalse(work.immediate_pre_oss)
        self.assertIsNone(work.end_date)
        self.assertEqual((immediate["grade"],immediate["basis"]),("medium","probable_immediate"))

    def test_noncorroborated_cards_do_not_supply_a_job_or_service(self):
        for r in (23,27,36,44,45):
            self.assertEqual(roles(r),[])
        self.assertIsNone(self.affs["james-a-spencer-occupation-b901"].end_date)
