"""Box 618 evidence and uncertainty guardrails."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1354_box618_closeout import (
    ARMY, OUT, PRENZEL, PRESNELL, PRESTER, PRESTON, PRETZAT, UNCERTAIN,
)


class Box618Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def update(self,row):
        return next(u for u in self.bundle.person_updates if u.person_id==self.people[row])

    def test_scope_keeps_conflict_and_nonmatches_out_of_affiliations(self):
        self.assertEqual({*range(37632,37647),37701,37702,37703},set(self.people))
        self.assertEqual(18,len(set(self.people.values())))
        self.assertEqual("conflicting_sources",self.update(PRENZEL).research_status)
        for row in (PRENZEL,37637,37638,37643,37701):
            self.assertEqual([],self.roles(row))
        self.assertEqual(Counter(high=1,medium=8,low=1),Counter(c.claim_confidence for c in self.bundle.claims))

    def test_cbs_lead_is_preserved_without_public_employment(self):
        c,=[c for c in self.bundle.claims if c.person_id==self.people[PRESNELL]]
        self.assertEqual(("low","withheld_low_confidence"),(c.claim_confidence,c.publication_status))
        self.assertEqual(3,len(c.sources))
        self.assertIsNone(c.affiliation_key)
        self.assertEqual([],self.roles(PRESNELL))
        update=self.update(PRESNELL)
        self.assertEqual("needs_identity_review", update.research_status)
        self.assertNotIn("CBS", update.identity_evidence)
        self.assertNotIn("CBS", update.next_action)

    def test_new_prester_variant_does_not_assign_radio_employer_or_ship(self):
        a,=self.roles(PRESTER)
        self.assertEqual(["Julije Prester"],self.update(PRESTER).name_variants)
        self.assertEqual("Radiotelegraphist",a.role_title)
        self.assertIsNone(a.organization_key)
        self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)

    def test_pretzat_student_project_and_army_study_not_employment(self):
        campus={a.organization_name_as_found:a for a in self.roles(PRETZAT) if a.relationship_type=="student"}
        self.assertEqual({"Carnegie Institute of Technology","Yale University"},set(campus))
        self.assertEqual("high",campus["Carnegie Institute of Technology"].claim_confidence)
        self.assertEqual(UNCERTAIN,campus["Yale University"].pre_oss_temporal_basis)
        self.assertFalse(any(a.relationship_type=="employment" for a in self.roles(PRETZAT)))

    def test_army_category_and_entry_dont_imply_school_or_employer(self):
        for row,(_,day,_,label,_) in ARMY.items():
            military,category,*_=self.roles(row)
            self.assertEqual((day,UNCERTAIN),(military.start_date,military.pre_oss_temporal_basis))
            self.assertFalse(military.immediate_pre_oss)
            self.assertIn(label,category.role_title)
            self.assertIsNone(category.organization_key)
        self.assertEqual("student",self.roles(PRESTON)[1].relationship_type)
