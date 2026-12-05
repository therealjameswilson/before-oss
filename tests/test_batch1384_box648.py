"""Box 648: preserve printed identity, qualification and employer distinctions."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1384_box648_closeout import (
    ALBERT, ALPHONSE, ALVIS, ANTONIO, ISHMAEL, OUT, OVID, RIVCHIN, RIVEGLIA, RIVES, RIVLIN,
)


class Box648Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={100*int(a.key.split("-")[2])+int(a.key.rsplit("-",1)[1]):a.person_id
                 for a in cls.bundle.research_attempts}

    def at(self,field,k):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[k]]

    def test_nonconsecutive_box_and_privacy_holds(self):
        self.assertEqual(set(self.ids),{39333,*range(39338,39347),*range(39401,39410)})
        self.assertEqual(len(set(self.ids.values())),19)
        for k in (ALVIS,RIVCHIN,ISHMAEL):
            self.assertFalse(self.at("affiliations",k))
        self.assertEqual(self.at("person_updates",ISHMAEL)[0].identity_status,"conflicting")

    def test_woodmont_candidate_remains_withheld(self):
        role,=self.at("affiliations",ALBERT)
        claim,=self.at("claims",ALBERT)
        self.assertEqual(role.organization_name_as_found,"Woodmont Country Club")
        self.assertEqual(role.publication_status,"needs_review")
        self.assertEqual(claim.publication_status,"needs_review")

    def test_yale_activity_and_world_war_one_records_are_qualified(self):
        roles=self.at("affiliations",RIVES)
        self.assertEqual([a.relationship_type for a in roles],["student","military_assignment","military_assignment"])
        self.assertTrue(all((a.claim_confidence,a.identity_confidence,a.publication_status)==
                            ("medium","probable","publish_qualified") for a in roles))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))

    def test_riveglia_correlated_card_does_not_supply_the_mill(self):
        army,occupation=self.at("affiliations",RIVEGLIA)
        self.assertEqual(army.start_date,"1943-03-09")
        self.assertIn("Weavers, textile",occupation.role_title)
        self.assertIsNone(occupation.organization_key)
        self.assertFalse(army.immediate_pre_oss)

    def test_rivlin_memoir_dates_a_lecture_not_the_end_of_training(self):
        a,=self.at("affiliations",RIVLIN)
        c,=self.at("claims",RIVLIN)
        self.assertEqual((a.key,a.pre_oss_temporal_basis),("benjamin-rivlin-army-b808","probable_immediate"))
        self.assertFalse(a.immediate_pre_oss)
        self.assertEqual(c.claim_type,"other_pre_oss_affiliation")
        self.assertIsNone(a.end_date)

    def test_rochester_occupation_has_no_inferred_employer_and_rizzo_filings_are_distinct(self):
        self.assertNotEqual(self.ids[ALPHONSE],self.ids[ANTONIO])
        _,tailor=self.at("affiliations",ALPHONSE)
        _,rubber=self.at("affiliations",ANTONIO)
        self.assertEqual((tailor.role_title,tailor.city,tailor.claim_confidence),("Tailor","Rochester","high"))
        self.assertIsNone(tailor.organization_key)
        self.assertIn("Rubber-goods",rubber.role_title)
        self.assertIsNone(rubber.organization_key)

    def test_ovid_radio_hobby_is_not_the_coded_occupation_or_employment(self):
        army,profession,amateur=self.at("affiliations",OVID)
        self.assertEqual(army.start_date,"1943-12-08")
        self.assertEqual((profession.relationship_type,amateur.relationship_type),("unknown","professional_affiliation"))
        self.assertTrue(all(a.organization_key is None for a in (profession,amateur)))
