from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1301_box565_recheck import (
    CARDS, CASES, FRYE, INTERVIEW, NUNEZ, NUNN, NYARADY, OUT, WMC,
)


class Box565ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {tuple(map(int, (a.key.split("-")[1][1:], a.key.rsplit("-", 1)[-1]))): a
                        for a in cls.bundle.research_attempts}
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}
        cls.claims = {c.affiliation_key: c for c in cls.bundle.claims}
        cls.sources = {s.key: s.stable_url for s in cls.bundle.sources}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def support(self, role):
        return {self.sources[s.source_key] for s in self.claims[role.key].sources if s.support_type == "supports"}

    def test_cohort_remains_individual_and_unverified_cases_route_to_archive(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(12, len(self.people))
        self.assertEqual({3}, {a.attempt_number for a in self.attempts.values()})
        for row in CASES:
            person = self.people[self.attempts[row].person_id]
            self.assertEqual("requires_archival_review", person.research_status)
            self.assertFalse(self.roles(row))
        self.assertEqual(Counter(confirmed=1, high=4, medium=4),
                         Counter(c.claim_confidence for c in self.bundle.claims))

    def test_nyarady_direct_fifth_army_transfer_not_hq_or_civilian_job(self):
        roles = self.roles(NYARADY)
        assignment, = [a for a in roles if a.immediate_pre_oss]
        self.assertEqual(("Fifth Army", "military_assignment", "explicit_immediate", "confirmed", "Italy"),
                         (assignment.organization_name_as_found, assignment.relationship_type,
                          assignment.pre_oss_temporal_basis, assignment.claim_confidence, assignment.country))
        self.assertEqual({INTERVIEW}, self.support(assignment))
        self.assertFalse(any("stonecut" in a.role_title.lower() for a in roles))
        self.assertTrue(any(a.start_date == "1942-04-06" for a in roles))

    def test_nunn_school_is_not_employment_and_wmc_is_qualified(self):
        roles = self.roles(NUNN)
        student = {a.organization_name_as_found: a for a in roles if a.relationship_type == "student"}
        self.assertEqual({"Occidental College", "Merton College"}, set(student))
        self.assertIn(FRYE, self.support(student["Merton College"]))
        assignment, = [a for a in roles if a.relationship_type == "government_assignment"]
        self.assertEqual("War Manpower Commission", assignment.organization_name_as_found)
        self.assertEqual(("medium", "publish_qualified"), (assignment.claim_confidence, assignment.publication_status))
        self.assertIn(WMC, self.support(assignment))
        self.assertIsNone(self.people[assignment.person_id].commissioned_officer)
        self.assertTrue(all(not a.last_civilian_pre_service and not a.immediate_pre_oss for a in roles))

    def test_army_codes_do_not_create_employers(self):
        for row, expected in ((NUNEZ, "Printing and publishing"), (NUNN, "Professional"), (NYARADY, "Decorator")):
            category, = [a for a in self.roles(row) if a.relationship_type == "unknown"]
            self.assertTrue(category.role_title.startswith(expected))
            self.assertEqual("medium", category.claim_confidence)
            self.assertIsNone(category.organization_key)
            self.assertNotEqual("named", category.employer_name_status)
        self.assertEqual(1, len(self.roles(NUNEZ)))
