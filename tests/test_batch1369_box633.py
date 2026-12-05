"""Keep documentary corrections, duplicate filings and occupation codes distinct."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1369_box633_closeout import (
    ARMY, CASES, LAW, LIEUTENANT, OUT, RAPALYEA, RAPAPORT, RANSMEIER, RANSOM, SECOND,
)


class Box633Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.b.research_attempts}

    def at(self,kind,row):
        return [d for d in getattr(self.b,kind) if d.person_id==self.ids[row]]

    def test_preserves_all_23_and_holds_separate_neighboring_names(self):
        self.assertEqual(set(CASES),set(range(10,33)))
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),23)
        self.assertNotEqual(self.ids[LAW],self.ids[LIEUTENANT])
        self.assertNotEqual(self.ids[RAPALYEA],self.ids[SECOND])
        for row in (13,16,17,18,LIEUTENANT,SECOND,RAPAPORT):
            self.assertFalse(self.at("affiliations",row))

    def test_named_law_firm_replaces_the_self_employment_assumption(self):
        aff,=self.at("affiliations",LAW)
        self.assertEqual(aff.key,"richard-raoul-duval-private-law-b788")
        self.assertEqual((aff.organization_name_as_found,aff.relationship_type),("Tobin & Tobin","employment"))
        self.assertEqual(aff.claim_confidence,"high")
        self.assertIsNone(aff.end_date)
        self.assertFalse(aff.last_civilian_pre_service or aff.immediate_pre_oss)

    def test_ransmeier_remains_a_verified_earlier_employer_not_last(self):
        emp,=[a for a in self.at("affiliations",RANSMEIER) if a.relationship_type=="employment"]
        self.assertEqual((emp.start_date,emp.end_date),("1940",None))
        self.assertFalse(emp.last_civilian_pre_service or emp.immediate_pre_oss)
        cl,=[c for c in self.at("claims",RANSMEIER) if c.affiliation_key==emp.key]
        self.assertEqual(cl.claim_type,"other_pre_oss_affiliation")
        self.assertIn("Office of Price Administration",cl.temporal_assessment)

    def test_ransom_collision_amends_claim_in_place(self):
        self.assertFalse(self.at("affiliations",RANSOM))
        claim,=self.at("claims",RANSOM)
        self.assertEqual(claim.key,"identity-robert-e-ransom-b788")
        self.assertEqual((claim.claim_confidence,claim.publication_status),("conflicting","conflicting"))
        update,=self.at("person_updates",RANSOM)
        self.assertEqual(update.identity_status,"conflicting")

    def test_army_intake_is_not_oss_intake_or_an_employer(self):
        for r,(date,_,label,_) in ARMY.items():
            if r==LAW:
                continue
            with self.subTest(r=r):
                roles=self.at("affiliations",r)
                intake,=[a for a in roles if a.relationship_type=="military_assignment"]
                self.assertEqual(intake.start_date,date)
                self.assertEqual(intake.pre_oss_temporal_basis,"temporal_relation_uncertain")
                cats=[a for a in roles if a.relationship_type=="unknown"]
                self.assertEqual(len(cats),int(label is not None))
                self.assertTrue(all(a.organization_name_as_found is None for a in cats))
                self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
