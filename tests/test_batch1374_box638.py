"""Regression checks for distinct jobs, schooling, and Army intake in Box 638."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1374_box638_closeout import (
    ARTHUR, CASES, FELIX, OUT, REIFKIND, REIFMAN,
)


class Box638Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {100 * int(a.key.split("-")[2]) + int(a.key.rsplit("-", 1)[1]): a.person_id
                   for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [entry for entry in getattr(self.bundle, field) if entry.person_id == self.ids[row]]

    def test_every_filing_and_no_cross_assignment(self):
        self.assertEqual(set(CASES), set(range(38716, 38747)) | {38801})
        self.assertEqual(set(self.ids), set(CASES))
        self.assertEqual(len(set(self.ids.values())), 32)
        for row in (38717, 38722, 38738, 38741, 38744):
            self.assertFalse(self.at("affiliations", row))
        for row in (38717, 38722, 38741):
            update, = self.at("person_updates", row)
            self.assertEqual(update.research_status, "conflicting_sources")
        self.assertIn("after OSS dissolution", self.at("research_attempts", 38738)[0].rejection_reasons)

    def test_reifkind_last_civilian_employer_is_not_immediate_pre_oss(self):
        employer, military, occupation = self.at("affiliations", REIFKIND)
        self.assertEqual((employer.organization_name_as_found, employer.relationship_type,
                          employer.role_title, employer.claim_confidence),
                         ("Library of Congress", "employment",
                          "Staff member, Division of Books for the Adult Blind", "high"))
        self.assertTrue(employer.last_civilian_pre_service)
        self.assertFalse(employer.immediate_pre_oss)
        self.assertEqual(employer.pre_oss_temporal_basis, "explicit_immediate")
        self.assertEqual(military.start_date, "1943-04-28")
        self.assertIn("Stenographers and typists", occupation.role_title)
        self.assertIsNone(occupation.organization_name_as_found)
        claim, = [c for c in self.at("claims", REIFKIND) if c.affiliation_key == employer.key]
        self.assertEqual({s.source_key.rsplit("-", 1)[1]: s.support_type for s in claim.sources},
                         {"loc44": "supports", "loc45": "supports", "army": "context_only"})

    def test_reichmann_partnership_disagreement_and_distinct_student_records(self):
        roles = {a.organization_name_as_found: a for a in self.at("affiliations", FELIX)}
        business, = [a for a in roles.values() if a.key == "reichmann-bookstore-b794"]
        self.assertEqual((business.start_date, business.end_date), (None, "1938"))
        for year in ("1926", "1927"):
            self.assertIn(year, business.research_notes)
        for university in ("University of Vienna", "University of Chicago"):
            self.assertEqual(roles[university].relationship_type, "student")
        training = roles["Leo Olschki & Co."]
        self.assertEqual((training.relationship_type, training.publication_status),
                         ("professional_affiliation", "publish_qualified"))

    def test_dairy_work_unnamed_follows_no_assumption_about_last_employer(self):
        roles = {a.relationship_type: a for a in self.at("affiliations", ARTHUR)}
        self.assertEqual(roles["employment"].employer_name_status, "unnamed")
        self.assertIsNone(roles["employment"].organization_name_as_found)
        self.assertFalse(roles["employment"].last_civilian_pre_service)
        self.assertIsNone(roles["student"].organization_name_as_found)
        self.assertTrue(roles["military_assignment"].immediate_pre_oss)
        self.assertEqual(roles["military_assignment"].key, "arthur-reinhardt-army-air-corps")

    def test_reifman_retrospective_agency_name_is_not_a_separate_job(self):
        study, work = self.at("affiliations", REIFMAN)
        self.assertEqual((study.organization_name_as_found, study.relationship_type),
                         ("University of Michigan", "student"))
        self.assertEqual(work.key, "reifman-opa-b795")
        self.assertTrue(work.last_civilian_pre_service)
        self.assertFalse(work.immediate_pre_oss)
        self.assertIn("28 August 1941", work.research_notes)

    def test_incomplete_army_name_has_qualified_no_school_category(self):
        military, student = self.at("affiliations", 38740)
        self.assertEqual(military.start_date, "1944-01-18")
        self.assertFalse(military.immediate_pre_oss)
        self.assertEqual((military.publication_status, student.publication_status),
                         ("publish_qualified", "publish_qualified"))
        self.assertEqual(student.relationship_type, "student")
        self.assertIsNone(student.organization_name_as_found)
