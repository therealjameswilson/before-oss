"""Verify Box 639 evidence categories and the interruption on page 388."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1375_box639_closeout import (
    ARMY, D, OUT, REISS, REMARQUE, REMENIH, REMER, REMLEY, RENE,
)


class Box639Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.by_row = {int(a.key.rsplit("-", 1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [x for x in getattr(self.bundle, field) if x.person_id == self.by_row[row]]

    def test_distinct_profiles_exclude_other_box(self):
        self.assertEqual(set(D), set(range(2,35))-{22})
        self.assertEqual(set(self.by_row), set(D))
        self.assertEqual(len(set(self.by_row.values())),32)

    def test_disputed_later_and_oss_era_evidence_not_assigned_prior_roles(self):
        for row in (9,29,REISS,RENE):
            self.assertFalse(self.at("affiliations",row))
        self.assertIn("after OSS dissolution", self.at("research_attempts",RENE)[0].research_notes)
        self.assertIn("OSS-era identity context", self.at("research_attempts",REISS)[0].research_notes)

    def test_remenih_school_not_employment_or_reserve_activation(self):
        enrollment,occupation,school=self.at("affiliations",REMENIH)
        self.assertEqual(enrollment.start_date,"1942-11-09")
        self.assertIn("activation unknown",enrollment.role_title)
        self.assertIsNone(occupation.organization_name_as_found)
        self.assertEqual((school.relationship_type,school.organization_name_as_found),
                         ("student","American Television Institute"))
        self.assertFalse(school.immediate_pre_oss)
        self.assertFalse(school.last_civilian_pre_service)

    def test_earlier_employment_does_not_replace_existing_pathways(self):
        one,=self.at("affiliations",REMER)
        self.assertEqual((one.organization_name_as_found,one.relationship_type,one.claim_confidence),
                         ("St. John's University, Shanghai","employment","high"))
        self.assertFalse(one.immediate_pre_oss or one.last_civilian_pre_service)
        three=self.at("affiliations",REMARQUE)
        self.assertEqual(len(three),4)
        self.assertEqual(sum(x.employer_name_status=="unnamed" for x in three),3)
        self.assertEqual(three[-1].organization_name_as_found,"Heinrich Vogt und Söhne")
        self.assertTrue(all(not x.immediate_pre_oss and not x.last_civilian_pre_service for x in three))

    def test_no_inferred_wgn_start_or_employers_from_army_dictionary(self):
        self.assertFalse(self.at("affiliations",REMLEY))
        for row in ARMY:
            military,category,*_=self.at("affiliations",row)
            self.assertEqual(military.relationship_type,"military_assignment")
            self.assertTrue("1940-01-01" < military.start_date < "1945-01-01")
            self.assertIsNone(category.organization_name_as_found)
            self.assertEqual(category.claim_confidence,"medium")
