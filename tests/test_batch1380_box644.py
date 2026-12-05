"""Box 644: date boundaries, held employment leads, and source uniqueness."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1380_box644_closeout import FELIX, OUT, RIDGELY, RIEDEMAN, RIEFMAN, RIENT, RICKS


class Box644Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={100*int(a.key.split("-")[2])+int(a.key.rsplit("-",1)[1]):a.person_id
                 for a in cls.bundle.research_attempts}

    def at(self,field,k):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[k]]

    def test_batch_bounds_and_non_transfer(self):
        self.assertEqual(set(self.ids),set(range(39140,39147))|set(range(39201,39221)))
        self.assertEqual(len(set(self.ids.values())),27)
        for k in (RIEDEMAN,RIEFMAN,39202):
            self.assertFalse(self.at("affiliations",k))
        self.assertEqual(self.at("person_updates",RIEFMAN)[0].identity_status,"conflicting")

    def test_ricks_school_is_not_paid_employment(self):
        roles=self.at("affiliations",RICKS)
        self.assertEqual({a.organization_name_as_found for a in roles if a.relationship_type=="student"},
                         {"The University of North Carolina","Richard J. Reynolds High School","Yale University School of Fine Arts"})
        advertising,=[a for a in roles if a.relationship_type=="employment"]
        self.assertEqual((advertising.city,advertising.employer_name_status,advertising.organization_key),
                         ("New York","unnamed",None))
        self.assertFalse(any(a.last_civilian_pre_service or a.immediate_pre_oss for a in roles))

    def test_doj_period_and_rient_instruction_are_qualified(self):
        a,=self.at("affiliations",RIDGELY)
        self.assertEqual((a.key,a.claim_confidence,a.identity_confidence),("harry-ridgely-doj-b804","medium","probable"))
        self.assertEqual((a.start_date,a.end_date),(None,None))
        self.assertFalse(a.immediate_pre_oss)
        german,=self.at("affiliations",RIENT)
        self.assertEqual((german.relationship_type,german.claim_confidence),("professional_affiliation","medium"))
        self.assertIsNone(german.organization_key)

    def test_named_newsroom_and_merchant_leads_stay_private(self):
        a,b=self.at("affiliations",FELIX)
        self.assertEqual(a.organization_name_as_found,"San Francisco News")
        self.assertEqual(b.organization_name_as_found,"American Merchant Marine")
        for row in (a,b):
            self.assertEqual(row.pre_oss_temporal_basis,"temporal_relation_uncertain")
            self.assertEqual(row.publication_status,"needs_review")
            self.assertFalse(row.immediate_pre_oss or row.last_civilian_pre_service)
        self.assertTrue(all(c.publication_status=="needs_review" for c in self.at("claims",FELIX)))

    def test_duplicate_reserve_cards_yield_one_dated_observation(self):
        military,code=self.at("affiliations",39141)
        self.assertEqual(military.start_date,"1942-07-02")
        self.assertIn("activation unknown",military.role_title)
        self.assertFalse(military.immediate_pre_oss)
        self.assertIsNone(code.organization_key)
