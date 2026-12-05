"""Keep confirmed service identity distinct from pre-OSS evidence."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1367_box631_closeout import (
    ARMY, CASES, JOE, JOSEPH, MICHAEL, MILTON, OUT, RAINEY, RALPH, RAMBIN,
)


class Box631Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.b.research_attempts}

    def at(self,member,row):
        return [obj for obj in getattr(self.b,member) if obj.person_id==self.ids[row]]

    def test_box_scope_and_one_review_per_person(self):
        self.assertEqual(set(CASES),set(range(2,25)))
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),23)
        self.assertEqual(len(self.b.person_updates),23)

    def test_raichle_firm_is_last_civilian_employer_not_navy_or_later_partner(self):
        roles=self.at("affiliations",JOSEPH)
        last,=[r for r in roles if r.last_civilian_pre_service]
        self.assertEqual(last.organization_name_as_found,"Harris, Upham & Co.")
        self.assertEqual((last.start_date,last.end_date,last.claim_confidence),("1935-04","1941","high"))
        self.assertEqual(last.role_title,"Denver office joint manager")
        navy,=[r for r in roles if r.relationship_type=="military_assignment"]
        self.assertEqual(navy.start_date,"1941")
        self.assertFalse(any(r.immediate_pre_oss for r in roles))
        self.assertEqual({r.organization_name_as_found for r in roles if r.relationship_type=="employment"},
                         {"Harris, Upham & Co.","Boettcher-Newton & Company","Otis & Company"})
        self.assertTrue(all(r.relationship_type!="employment" for r in self.at("affiliations",MILTON)))

    def test_signed_navy_match_confirms_joe_without_loaning_him_michaels_history(self):
        self.assertNotEqual(self.ids[JOE],self.ids[MICHAEL])
        update,=self.at("person_updates",JOE)
        self.assertEqual(update.identity_status,"confirmed")
        claim,=self.at("claims",JOE)
        self.assertEqual(claim.claim_type,"identity")
        self.assertEqual(claim.claim_confidence,"confirmed")
        self.assertFalse(self.at("affiliations",JOE))
        self.assertFalse(self.at("affiliations",MICHAEL))
        self.assertFalse(self.at("affiliations",RALPH))

    def test_card_categories_remain_unnamed_and_reserve_is_not_activation(self):
        for r,(day,label,_) in ARMY.items():
            with self.subTest(row=r):
                roles=self.at("affiliations",r)
                army,=[a for a in roles if a.relationship_type=="military_assignment"]
                category,=[a for a in roles if a.relationship_type=="unknown"]
                self.assertEqual(army.start_date,day)
                self.assertEqual(army.claim_confidence,"high" if r==RAMBIN else "medium")
                self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
                self.assertIn(label,category.role_title)
                self.assertIsNone(category.organization_key)
                if r==RAINEY:
                    self.assertEqual(army.organization_name_as_found,"Enlisted Reserve Corps")
                    self.assertIn("activation unknown",army.role_title)
