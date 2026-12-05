"""Regression checks for evidence boundaries in the Box 654 review."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1390_box654_closeout import (
    ALFONSO, DAVID, OUT, PIERRE, RODITI, RODRIGO, SELDEN,
)


class Box654Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(x.key.rsplit("-",1)[1]):x.person_id for x in cls.bundle.research_attempts}

    def at(self, field, row):
        return [record for record in getattr(self.bundle, field) if record.person_id == self.ids[row]]

    def test_all_twenty_printed_filings_stay_distinct(self):
        self.assertEqual(set(self.ids), set(range(11,31)))
        self.assertEqual(len(set(self.ids.values())), 20)

    def test_roditi_earlier_named_employer_but_no_owi_transfer(self):
        student, fellow, teacher, broadcaster = self.at("affiliations", RODITI)
        self.assertEqual(student.relationship_type, "student")
        self.assertEqual(fellow.relationship_type, "professional_affiliation")
        self.assertEqual((teacher.organization_name_as_found, teacher.employer_name_status),
                         ("University of Kansas City", "named"))
        self.assertIsNone(teacher.start_date)
        self.assertFalse(teacher.last_civilian_pre_service)
        self.assertFalse(teacher.immediate_pre_oss)
        self.assertEqual(broadcaster.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertEqual(broadcaster.publication_status, "publish_qualified")
        self.assertIsNone(broadcaster.start_date)
        self.assertFalse(broadcaster.immediate_pre_oss)
        self.assertIn("13 June 1942", broadcaster.research_notes)

    def test_rodnick_federal_assignments_are_separate_not_predecessors(self):
        bia, ccc, nps = self.at("affiliations", DAVID)
        self.assertIn("Bureau of Indian Affairs", bia.organization_name_as_found)
        self.assertEqual(ccc.organization_name_as_found, "CCC SP-19")
        self.assertEqual(ccc.start_date, "1941-08-28")
        self.assertEqual(nps.key, "david-rodnick-nps-b814")
        self.assertIsNone(nps.end_date)
        self.assertTrue(all(a.relationship_type == "government_assignment" for a in (bia,ccc,nps)))
        self.assertTrue(all(not a.immediate_pre_oss for a in (bia,ccc,nps)))

    def test_civilian_categories_do_not_name_workplaces(self):
        for row, needle, grade in [(13,"taxi","medium"),(28,"other than process firemen","high")]:
            with self.subTest(row=row):
                enlistment, category = self.at("affiliations", row)
                self.assertEqual(enlistment.claim_confidence, grade)
                self.assertIn(needle, category.role_title)
                self.assertFalse(category.immediate_pre_oss)
                self.assertFalse(category.last_civilian_pre_service)
                self.assertIsNone(category.organization_key)
                self.assertIsNone(category.organization_name_as_found)

    def test_reporter_lead_is_private_and_no_named_employer(self):
        self.assertFalse(self.at("affiliations", PIERRE))
        lead, = self.at("claims", PIERRE)
        self.assertEqual((lead.claim_confidence,lead.publication_status),("low","withheld_low_confidence"))
        self.assertIn("does not give middle initial P.", lead.claim_text)

    def test_rodman_corroboration_and_two_distinct_rodrigo_roles(self):
        claim, = self.at("claims", SELDEN)
        self.assertEqual({s.source_key.rsplit("-",1)[1] for s in claim.sources}, {"loc","yale"})
        army, bank = self.at("affiliations", RODRIGO)
        self.assertFalse(army.immediate_pre_oss)
        self.assertEqual(army.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertTrue(bank.last_civilian_pre_service)
        self.assertIsNone(bank.end_date)
        update, = self.at("person_updates", ALFONSO)
        self.assertEqual(update.research_status, "needs_temporal_review")
        self.assertFalse(self.at("affiliations", ALFONSO))  # retain the separately cited Army G-2 role
