"""Box 646 chronology and publication boundaries."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1382_box646_closeout import OUT, RINALDI, RIOCH, RIPLEY, RIPLOW


class Box646Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self,field,r):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[r]]

    def test_box_is_complete_and_rinaldi_citation_is_identity_not_employment(self):
        self.assertEqual(set(self.ids),set(range(1,20)))
        self.assertEqual(len(set(self.ids.values())),19)
        self.assertFalse(self.at("affiliations",RINALDI))
        claim,=self.at("claims",RINALDI)
        self.assertEqual((claim.claim_type,claim.claim_confidence),("identity","high"))
        self.assertEqual(len(claim.sources),3)

    def test_rioch_institutional_roles_differ_and_hospital_claims_both_cite_staff(self):
        roles=self.at("affiliations",RIOCH)
        earlier=[a for a in roles if a.relationship_type=="professional_affiliation"]
        self.assertEqual(len(earlier),2)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in earlier))
        employer,=[a for a in roles if a.relationship_type=="employment"]
        self.assertEqual((employer.key,employer.pre_oss_temporal_basis),
                         ("janet-rioch-presbyterian-b806","strongly_date_bounded"))
        self.assertTrue(employer.immediate_pre_oss and employer.last_civilian_pre_service)
        sequencing=[c for c in self.at("claims",RIOCH) if c.affiliation_key==employer.key]
        self.assertEqual({c.claim_type for c in sequencing},
                         {"immediate_pre_oss_affiliation","last_civilian_pre_service"})
        for c in sequencing:
            self.assertTrue(any(ref.source_key.endswith("-assessment") for ref in c.sources))

    def test_ripley_expedition_and_study_are_not_treated_as_employment(self):
        roles=self.at("affiliations",RIPLEY)
        self.assertEqual({a.organization_name_as_found for a in roles if a.relationship_type=="student"},
                         {"Yale University","Columbia University"})
        expedition,=[a for a in roles if a.relationship_type=="professional_affiliation"]
        self.assertEqual(expedition.organization_name_as_found,"Denison-Crockett South Pacific Expedition")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))

    def test_tank_destroyer_assignment_is_not_an_inferred_transfer(self):
        a,=self.at("affiliations",RIPLOW)
        self.assertEqual((a.key,a.claim_confidence),("robert-riplow-army-b806","confirmed"))
        self.assertIsNone(a.end_date)
        self.assertFalse(a.immediate_pre_oss)
        c,=self.at("claims",RIPLOW)
        self.assertEqual(c.claim_type,"other_pre_oss_affiliation")

    def test_army_code_and_postwar_oil_lead_never_name_civilian_employer(self):
        _,occupation=self.at("affiliations",11)
        self.assertIsNone(occupation.organization_key)
        self.assertIn("apprentices",occupation.role_title)
        a,=self.at("affiliations",15)
        self.assertEqual(a.relationship_type,"military_assignment")
        self.assertEqual(a.pre_oss_temporal_basis,"temporal_relation_uncertain")
