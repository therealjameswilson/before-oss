"""Regressions for the Box 656 archival determinations."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1392_box656_closeout import CARDS, OUT, ROCKNE, ROGNE, ROOT


class Box656Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def for_row(self, field, row):
        return [record for record in getattr(self.bundle,field) if record.person_id==self.ids[row]]

    def test_full_box_excludes_rohe_and_does_not_merge_martin_rogers(self):
        self.assertEqual(set(self.ids),set(range(4,27))|{28})
        self.assertEqual(len(set(self.ids.values())),24)
        self.assertNotEqual(self.ids[15],self.ids[16])
        self.assertFalse(self.for_row("affiliations",15) or self.for_row("affiliations",16))

    def test_army_categories_are_not_employers_or_last_pre_oss_assignments(self):
        for row in CARDS:
            with self.subTest(row=row):
                army,category=self.for_row("affiliations",row)
                self.assertEqual(army.relationship_type,"military_assignment")
                self.assertEqual(category.relationship_type,"unknown")
                self.assertIsNone(category.organization_key)
                self.assertIsNone(category.employer_name_status)
                self.assertFalse(army.immediate_pre_oss or category.last_civilian_pre_service)
                self.assertEqual(army.claim_confidence,"high" if row==18 else "medium")
        for row in (6,20):
            update,=self.for_row("person_updates",row)
            self.assertEqual(update.research_status,"conflicting_sources")
            self.assertFalse(self.for_row("affiliations",row))

    def test_yale_employer_and_earlier_state_appointment_are_separate(self):
        yale,state=self.for_row("affiliations",9)
        self.assertEqual((yale.employer_name_status,yale.start_date,yale.end_date),("named","1935","1942"))
        self.assertEqual(state.relationship_type,"government_assignment")
        self.assertFalse(yale.immediate_pre_oss or state.immediate_pre_oss)

    def test_rogne_alias_review_retracts_employer_and_keeps_documented_crew_roles(self):
        path=ROOT/"research/entity_review_decisions_batch-1392_2026-12-05.csv"
        with path.open(newline="",encoding="utf-8") as f:
            decisions=list(csv.DictReader(f))
        self.assertEqual({(d["target_type"],d["decision"]) for d in decisions},
                         {("affiliation","rejected"),("claim","rejected"),("person_entity",f"merge_into:{ROGNE}")})
        self.assertEqual(decisions[-1]["target_id"],ROCKNE)
        liss,army=self.for_row("affiliations",25)
        self.assertEqual(liss.relationship_type,"professional_affiliation")
        self.assertFalse(liss.last_civilian_pre_service)
        self.assertEqual(army.key,"sverre-rogne-99th-b817")
        self.assertFalse(army.immediate_pre_oss)
        self.assertEqual({u.research_status for u in self.bundle.person_updates if u.person_id in {ROGNE,ROCKNE}},
                         {"needs_temporal_review"})
