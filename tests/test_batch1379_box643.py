"""Separate named civilian employment from military assignments and study."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1379_box643_closeout import ALLEN, CAPT, MELVIN, OUT, ROY


class Box643Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self,field,row):
        return [item for item in getattr(self.bundle,field) if item.person_id==self.ids[row]]

    def test_original_filings_and_cautious_identity(self):
        self.assertEqual(set(self.ids),set(range(2,40))-{24})
        self.assertEqual(len(set(self.ids.values())),37)
        self.assertNotEqual(self.ids[ALLEN],self.ids[CAPT])
        self.assertFalse(self.at("affiliations",CAPT))
        roy,=self.at("person_updates",ROY)
        self.assertEqual(roy.identity_status,"confirmed")
        self.assertEqual(set(roy.name_variants),{"Roy K Richerson","Roy Kirby Rickerson"})
        self.assertFalse(self.at("affiliations",ROY))

    def test_woc_role_keeps_civilian_and_coi_slots_distinct(self):
        woc,=[a for a in self.at("affiliations",ALLEN) if a.last_civilian_pre_service]
        self.assertEqual((woc.key,woc.organization_name_as_found,woc.role_title),
                         ("allen-r-richter-communications-b803","Tri-City Broadcasting Co.","Chief engineer, radio station WOC"))
        self.assertIsNone(woc.end_date)
        self.assertIsNone(woc.start_date)
        self.assertFalse(woc.immediate_pre_oss)
        claim,=[c for c in self.at("claims",ALLEN) if c.affiliation_key==woc.key]
        self.assertEqual((claim.key,claim.claim_type),("occupation-allen-r-richter-b803","last_civilian_pre_service"))
        coi,=[a for a in self.at("affiliations",ALLEN) if a.immediate_pre_oss]
        self.assertEqual((coi.organization_name_as_found,coi.relationship_type),("Coordinator of Information","government_assignment"))
        self.assertFalse(coi.last_civilian_pre_service)
        self.assertTrue(any(a.role_title=="Army Signal Corps officer candidate"
                            and not a.immediate_pre_oss for a in self.at("affiliations",ALLEN)))

    def test_melvin_study_not_employment_or_proven_immediate(self):
        studies=[a for a in self.at("affiliations",MELVIN) if a.relationship_type=="student"]
        self.assertEqual({a.organization_name_as_found for a in studies},{"Boston Latin School","University of Pennsylvania"})
        self.assertFalse(any(a.last_civilian_pre_service or a.immediate_pre_oss for a in studies))
        army,=[a for a in self.at("affiliations",MELVIN) if a.relationship_type=="military_assignment"]
        self.assertEqual(army.start_date,"1943-02-24")

    def test_cards_indicate_categories_not_a_named_employer(self):
        self.assertFalse(self.at("affiliations",6))
        self.assertFalse(self.at("affiliations",17))
        for k in (3,7,8,18,19,35):
            _,code=self.at("affiliations",k)
            self.assertIn("Army civilian category",code.role_title)
            self.assertIsNone(code.organization_name_as_found)
            self.assertFalse(code.last_civilian_pre_service)
