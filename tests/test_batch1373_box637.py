"""Regression checks for Box 637 earlier work, disputed grades and Army chronology."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1373_box637_closeout import (
    ARMY, CASES, HANS, LEWIS, OUT, RAYMOND, REHM,
)


class Box637Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={100*int(a.key.split("-")[2])+int(a.key.rsplit("-",1)[1]):a.person_id
                 for a in cls.bundle.research_attempts}

    def at(self,field,k):
        return [r for r in getattr(self.bundle,field) if r.person_id==self.ids[k]]

    def test_both_pages_and_raymond_conflict_without_inherited_army_card(self):
        self.assertEqual(set(CASES),set(range(38635,38647))|set(range(38701,38716)))
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),27)
        self.assertFalse(self.at("affiliations",RAYMOND))
        u,=self.at("person_updates",RAYMOND)
        self.assertEqual(u.research_status,"conflicting_sources")
        self.assertIn("middle-initial column",u.identity_evidence)

    def test_rehm_first_person_named_firm_distinct_from_qualified_finance(self):
        roles={a.organization_name_as_found:a for a in self.at("affiliations",REHM)}
        hardware=roles["Hibbard, Spencer, Bartlett & Co."]
        finance=roles["Brown Brothers Harriman"]
        self.assertEqual((hardware.relationship_type,hardware.claim_confidence,hardware.employer_name_status),
                         ("employment","high","named"))
        self.assertEqual(finance.publication_status,"publish_qualified")
        self.assertIn("unnamed investment trust",finance.research_notes)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles.values()))
        self.assertEqual(roles["University of Chicago"].relationship_type,"student")
        self.assertEqual(roles[None].relationship_type,"retired")

    def test_rehfisch_directorship_and_bbc_chronology_are_separate(self):
        roles={a.organization_name_as_found:a for a in self.at("affiliations",HANS)}
        self.assertEqual(roles["Central-Theater"].role_title,"Co-director")
        self.assertEqual(roles["Central-Theater"].start_date,"1922")
        self.assertEqual(roles["Berliner Staatsschauspiel"].relationship_type,"professional_affiliation")
        self.assertEqual(roles[None].employer_name_status,"unnamed")
        bbc=roles["BBC"]
        self.assertEqual(bbc.key,"rehfisch-bbc-b794")
        self.assertEqual(bbc.publication_status,"publish_qualified")
        self.assertEqual(bbc.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertEqual((bbc.start_date,bbc.end_date),(None,None))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles.values()))
        org,=[a for a in self.bundle.organizations if a.key=="bbc-b794"]
        self.assertEqual(org.historical_name,"British Broadcasting Corporation")

    def test_reserve_date_not_offered_as_active_start_or_oss_transfer(self):
        for k,(day,_,_,_,_) in ARMY.items():
            military,civilian=self.at("affiliations",k)
            self.assertEqual((military.relationship_type,military.start_date),("military_assignment",day))
            self.assertIsNone(civilian.organization_name_as_found)
            self.assertFalse(any(a.immediate_pre_oss for a in (military,civilian)))
        reserve,=[a for a in self.at("affiliations",LEWIS) if a.relationship_type=="military_assignment"]
        self.assertIn("activation unknown",reserve.role_title)
