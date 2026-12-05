"""Regression checks for the distinct COI and OSS timeline and Army conflicts."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1387_box651_closeout import (
    ALBERT, ARTHUR, CARDS, DAVID, EDWARD, GEROID, MARCEL, OUT, PRE_FOUNDATION,
)


class Box651Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(x.key.rsplit("-",1)[1]):x.person_id for x in cls.bundle.research_attempts}

    def at(self, field, row):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[row]]

    def test_two_page_scope(self):
        self.assertEqual(set(self.ids),{1,2,*range(28,47)})
        self.assertEqual(len(set(self.ids.values())),21)

    def test_coi_is_the_federal_predecessor_not_the_university(self):
        for row in (GEROID,ARTHUR):
            with self.subTest(row=row):
                immediate,=[a for a in self.at("affiliations",row) if a.immediate_pre_oss]
                self.assertEqual((immediate.relationship_type,immediate.claim_confidence),("government_assignment","high"))
                self.assertTrue(immediate.organization_key.endswith("-coi"))
        study,=[a for a in self.at("affiliations",ARTHUR) if a.relationship_type=="student"]
        self.assertEqual(study.key,"arthur-robinson-ohio-state-student")
        self.assertIsNone(study.end_date)
        last,=[a for a in self.at("affiliations",GEROID) if a.last_civilian_pre_service]
        self.assertEqual(last.key,"geroid-robinson-columbia-history-faculty")
        self.assertFalse(last.immediate_pre_oss)

    def test_peattie_project_does_not_imply_a_payroll_employer(self):
        lead,=[a for a in self.at("affiliations",ARTHUR) if a.relationship_type=="professional_affiliation"]
        self.assertIsNone(lead.organization_key)
        self.assertFalse(lead.last_civilian_pre_service)

    def test_early_editorial_employers_are_distinct(self):
        earlier=[a for a in self.at("affiliations",GEROID) if a.employer_name_status=="named"]
        self.assertEqual({a.organization_name_as_found for a in earlier},{"The Dial","The Freeman"})
        self.assertTrue(all(a.start_date is None and a.end_date is None for a in earlier))

    def test_legacy_conflicts_keep_stable_keys_and_disallow_direct_transfer(self):
        for row,key in ((ALBERT,"albert-robichaud-us-army-b811"),(MARCEL,"marcel-robich-34th-bomb-group-b811")):
            with self.subTest(row=row):
                disputed,=[a for a in self.at("affiliations",row) if a.key==key]
                self.assertEqual((disputed.publication_status,disputed.claim_confidence),("conflicting","conflicting"))
                self.assertFalse(disputed.immediate_pre_oss)
                self.assertIsNone(disputed.start_date)
        disputed,=[c for c in self.at("claims",ALBERT) if c.claim_confidence=="conflicting"]
        self.assertIn("24 April 1942",disputed.claim_text)
        self.assertIn("1941",disputed.claim_text)
        teaching,=[a for a in self.at("affiliations",ALBERT) if a.relationship_type=="employment"]
        self.assertEqual(teaching.city,"Lewiston")
        self.assertIsNone(teaching.organization_key)

    def test_pre_foundation_and_post_dissolution_cutoffs(self):
        for row in CARDS:
            with self.subTest(row=row):
                army,category=self.at("affiliations",row)
                self.assertEqual(army.claim_confidence,"high" if row in PRE_FOUNDATION else "medium")
                self.assertIsNone(category.organization_key)
                self.assertFalse(army.immediate_pre_oss)
        for row in (EDWARD,DAVID):
            self.assertFalse(self.at("affiliations",row))
