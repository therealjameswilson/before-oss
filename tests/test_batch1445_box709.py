"""Verify Box 709 chronology, evidence, and protected-match gates."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1445_box709_closeout import CARDS, OUT, ROWS, WITHHELD, roles


class Batch1445Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_unique_review_for_each_filing(self):
        self.assertEqual(set(ROWS), {(426,33)} | {(426,r) for r in range(35,47)} | {(427,r) for r in range(1,9)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),21)
        self.assertEqual(len(CARDS),5)

    def test_sichel_later_unnamed_job_supersedes_bordeaux(self):
        records = {a.key:a for a in self.bundle.affiliations}
        bordeaux = records["peter-sichel-h-sichel-sohne-apprentice"]
        last, = (a for a in records.values() if a.last_civilian_pre_service)
        self.assertFalse(bordeaux.last_civilian_pre_service)
        self.assertEqual(last.employer_name_status,"unnamed")
        self.assertIsNone(last.organization_key)
        self.assertEqual(bordeaux.person_id,last.person_id)
        self.assertTrue(records["peter-sichel-army-medical-corps"].immediate_pre_oss)
        self.assertIsNone(records["peter-sichel-army-medical-corps"].start_date)
        self.assertEqual(roles((426,40))[0]["start"],"1942-09-21")
        self.assertFalse(roles((426,41)))

    def test_withheld_cards_and_unbridged_personnel_are_not_roles(self):
        self.assertTrue(all(not roles(pos) for pos in WITHHELD))
        self.assertFalse(roles((426,43)))
        self.assertEqual(len(roles((426,44))),2)
        self.assertFalse(any("Osterley" in (a.role_title or "") for a in self.bundle.affiliations))

    def test_sidley_has_occupation_but_not_assumed_oss_sequence(self):
        [sidley] = roles((427,8))
        self.assertEqual(sidley["basis"],"temporal_relation_uncertain")
        self.assertEqual(sidley["grade"],"medium")
        self.assertIsNone(sidley["org"])
        self.assertFalse(sidley["immediate"])

    def test_manual_distinguishes_automobile_manufacturing_from_aircraft(self):
        self.assertEqual(CARDS[(426,35)][1:3],("702",174))
        _,occupation = roles((426,35))
        self.assertIn("automobile manufacturing",occupation["role"])
        public_record, = (a for a in self.bundle.affiliations if a.key=="b1445-box709-p426-35-2")
        self.assertEqual(public_record.role_title,occupation["role"])
        self.assertIsNone(public_record.organization_key)
