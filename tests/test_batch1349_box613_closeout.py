"""Box 613 review: keep the Portolos files separate and test withdrawal."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1349_box613_closeout import ARMY, GEORGIOS, OUT, PORTO, POSELEY, WILLIAM


class Box613Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_all_fifteen_filings_and_fourteen_new_claims(self):
        self.assertEqual(set(range(10,25)),set(self.people))
        self.assertEqual(15,len(set(self.people.values())))
        self.assertEqual(Counter(high=1,medium=14),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertEqual(1,sum(c.publication_status=="needs_review" for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))

    def test_portolos_separate_identity_and_specific_army_cards(self):
        self.assertNotEqual(self.people[GEORGIOS],self.people[WILLIAM])
        george,cooks=self.roles(GEORGIOS)
        bill,managers,_=self.roles(WILLIAM)
        self.assertEqual("1942-10-12",george.start_date)
        self.assertEqual(george.start_date,bill.start_date)
        self.assertIn("Cooks",cooks.role_title)
        self.assertIn("Hotel and restaurant managers",managers.role_title)
        self.assertIn("additional Army initial",bill.research_notes)
        self.assertIsNone(cooks.organization_key)
        self.assertIsNone(managers.organization_key)

    def test_later_company_c_removed_from_pre_oss_projection(self):
        _,_,later=self.roles(WILLIAM)
        self.assertEqual("william-portolos-10th-mountain-b768",later.key)
        self.assertEqual("needs_review",later.publication_status)
        self.assertIn("April 1945",later.date_precision)
        self.assertIsNone(later.start_date)
        self.assertFalse(later.immediate_pre_oss)
        claim=next(c for c in self.bundle.claims if c.affiliation_key==later.key)
        self.assertEqual("needs_review",claim.publication_status)
        self.assertTrue(any(s.source_key.endswith("87th-1945") for s in claim.sources))

    def test_premature_dates_and_employers_not_inferred(self):
        for row in ARMY:
            entry,occupation,*_=self.roles(row)
            self.assertFalse(entry.immediate_pre_oss or occupation.last_civilian_pre_service)
            self.assertIsNone(occupation.employer_name_status)
            self.assertEqual("documented_prewar" if row==PORTO else "temporal_relation_uncertain",
                             entry.pre_oss_temporal_basis)
        self.assertEqual("1941-02-03",self.roles(PORTO)[0].start_date)
        self.assertIn("Reserve entry is not activation",self.roles(22)[0].research_notes)

    def test_candidate_and_conflicting_army_cards_stay_unattributed(self):
        for row in (11,12,13,15,18,POSELEY,24):
            self.assertEqual([],self.roles(row))
        self.assertEqual("needs_identity_review",next(u.research_status for u in self.bundle.person_updates
                                                     if u.person_id==self.people[POSELEY]))
