"""Verify the Box 603 boundary and keep civilian, military and wartime evidence distinct."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1339_box603_closeout import (
    CASES, OUT, PAUL, PHYSIOC, RO, SANTO, WALLACE, WILLIAM,
)


class Box603CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {
            int(a.key.split("-")[1][1:]) * 100 + int(a.key.rsplit("-", 1)[-1]): a.person_id
            for a in cls.bundle.research_attempts
        }

    def roles(self, k):
        return [r for r in self.bundle.affiliations if r.person_id == self.people[k]]

    def update(self, k):
        return next(u for u in self.bundle.person_updates if u.person_id == self.people[k])

    def test_scope_and_working_statuses(self):
        self.assertEqual(set(range(36744, 36747)) | set(range(36801, 36827)), set(CASES))
        self.assertEqual(set(CASES), self.people.keys())
        self.assertEqual(29, len(set(self.people.values())))
        self.assertEqual(
            Counter(requires_archival_review=7, needs_temporal_review=10,
                    needs_identity_review=11, documented_prewar_employer_found=1),
            Counter(u.research_status for u in self.bundle.person_updates),
        )

    def test_pyrene_coi_relief_and_education_are_distinct(self):
        pyrene, ambulance, coi, academy = self.roles(WALLACE)
        self.assertEqual(
            ("self_employment", "volunteer", "government_assignment", "student"),
            tuple(r.relationship_type for r in (pyrene, ambulance, coi, academy)),
        )
        self.assertEqual(("The Pyrene Company Limited", "1914", "high"),
                         (pyrene.organization_name_as_found, pyrene.start_date, pyrene.claim_confidence))
        self.assertEqual(("Director, Special Information Service", "high"),
                         (coi.role_title, coi.claim_confidence))
        self.assertEqual("high_confidence", self.update(WALLACE).identity_status)
        self.assertTrue(all(not r.immediate_pre_oss and not r.last_civilian_pre_service
                            for r in self.bundle.affiliations))

    def test_wartime_order_and_postwar_work_do_not_create_earlier_roles(self):
        self.assertFalse(self.roles(RO))
        self.assertFalse(self.roles(SANTO))
        self.assertEqual(("confirmed", "requires_archival_review"),
                         (self.update(RO).identity_status, self.update(RO).research_status))
        self.assertEqual("probable", self.update(SANTO).identity_status)
        self.assertEqual("probable", self.update(PHYSIOC).identity_status)
        school, = self.roles(PHYSIOC)
        self.assertEqual(("student", "medium"), (school.relationship_type, school.claim_confidence))

    def test_civilian_codes_are_not_employers_and_sequence_is_qualified(self):
        army, occupation = self.roles(PAUL)
        self.assertEqual(("1941-06-18", "documented_prewar", "high"),
                         (army.start_date, army.pre_oss_temporal_basis, army.claim_confidence))
        self.assertIsNone(occupation.organization_key)
        self.assertEqual("unknown", occupation.relationship_type)
        self.assertEqual("Enlisted Reserve Corps entry", self.roles(36801)[0].role_title)
        for k in (WILLIAM, 36805):
            only, = self.roles(k)
            self.assertEqual(("military_assignment", "temporal_relation_uncertain"),
                             (only.relationship_type, only.pre_oss_temporal_basis))

    def test_claims_are_cited_and_rated(self):
        self.assertEqual(Counter(high=3, medium=22), Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
