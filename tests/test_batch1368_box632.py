"""Regression gates for Box 632 employer, student, and commission evidence."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1368_box632_closeout import (
    ARMY, CASES, OUT, RAMSBOTHAM, RANCOURT, RANNEY, RANSBURG, RESERVE,
)


class Box632Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {
            int(page)*100+int(row): a.person_id
            for a in cls.b.research_attempts
            for page,row in [a.key.split("-")[-3::2]]
        }

    def at(self, member, row):
        return [x for x in getattr(self.b,member) if x.person_id==self.ids[row]]

    def test_every_printed_filing_and_separate_lookalikes(self):
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),31)
        self.assertNotEqual(self.ids[RANCOURT],self.ids[38339])
        for row in (38325,38327,RANCOURT,38339,38403,RANSBURG):
            self.assertFalse(self.at("affiliations",row))

    def test_ranney_dated_stations_not_inferred_last_lead(self):
        work = sorted(self.at("affiliations",RANNEY),key=lambda x:x.start_date)
        self.assertEqual([(x.organization_name_as_found,x.start_date,x.claim_confidence) for x in work],
                         [("WFMJ","1939-09","high"),("WRRN","1941-10","high")])
        self.assertTrue(all(x.relationship_type=="employment" for x in work))
        self.assertFalse(any(x.immediate_pre_oss or x.last_civilian_pre_service or x.end_date for x in work))
        self.assertIn("KPAC",work[1].research_notes)

    def test_ramsbotham_revised_in_place_and_no_transfer(self):
        roles = {a.relationship_type:a for a in self.at("affiliations",RAMSBOTHAM)}
        war,corps,student=(roles[k] for k in ("government_assignment","military_assignment","student"))
        self.assertEqual(war.key,"peter-ramsbotham-war-office-b787")
        self.assertEqual((war.start_date,war.end_date),(None,None))
        self.assertEqual(corps.key,"peter-ramsbotham-intelligence-corps-b787")
        self.assertEqual(corps.start_date,"1944-06-09")
        self.assertEqual(corps.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertEqual(student.end_date,"1940")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles.values()))
        claim,=[a for a in self.at("claims",RAMSBOTHAM) if a.claim_type=="identity"]
        self.assertEqual(claim.claim_confidence,"confirmed")

    def test_army_card_status_not_occupation_employer_or_active_duty(self):
        for row,(day,code,layout,_,_) in ARMY.items():
            with self.subTest(row=row):
                roles=self.at("affiliations",row)
                intake,=[a for a in roles if a.relationship_type=="military_assignment"]
                category,=[a for a in roles if a is not intake]
                self.assertEqual(intake.start_date,day)
                self.assertEqual(category.relationship_type,"student" if code=="992" else "unknown")
                self.assertIsNone(category.organization_key)
                self.assertIsNone(category.organization_name_as_found)
                self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
                if layout==RESERVE:
                    self.assertIn("activation unknown",intake.role_title)
