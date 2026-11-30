"""Guard the page 207 boundary between an occupation, employer and assignment."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1117_page207_army_careers as review


class Page207ArmyCareerTests(unittest.TestCase):
    def setUp(self):
        payload, self.decisions = review.build()
        self.bundle = EvidenceBundle.model_validate(payload)

    def test_seventeen_first_reviews_and_thirteen_protected_decisions(self):
        self.assertEqual(EvidenceBundle.model_validate_json(review.OUTPUT.read_text()), self.bundle)
        self.assertEqual(17, len({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1}))
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual({d[0] for d in self.decisions}, {d["target_id"] for d in decisions})
        self.assertEqual(12, sum(d["decision"] == "accepted" for d in decisions))
        self.assertEqual(1, sum(d["decision"] == "rejected" for d in decisions))
        self.assertEqual(2, sum(review.HOLD_999 in d["rationale"] for d in decisions))

    def test_no_affiliation_for_the_two_999_entries_or_different_surname(self):
        held = {review.GEORGE, review.JANE}
        held |= {line.split("|")[1] for line in review.ROWS.splitlines() if line.split("|")[5] == "999"}
        self.assertFalse(held & {a.person_id for a in self.bundle.affiliations})
        coded = [a for a in self.bundle.affiliations if a.occupation]
        self.assertEqual(10, len(coded))
        self.assertEqual(4, sum(a.pre_oss_temporal_basis == "documented_prewar" for a in coded))
        self.assertTrue(all(a.organization_key is None and a.relationship_type == "unknown" and
                            a.start_date == a.end_date for a in coded))

    def test_states_and_universities_do_not_inherit_each_others_roles_or_confidence(self):
        employer, = (a for a in self.bundle.affiliations if a.relationship_type == "employment")
        self.assertEqual((review.JOSEPH, "State of Illinois", "confirmed"),
                         (employer.person_id, employer.organization_name_as_found, employer.claim_confidence))
        college, = (a for a in self.bundle.affiliations if a.person_id == review.DAVID and a.relationship_type == "student")
        self.assertEqual(review.P+"princeton-org", college.organization_key)
        instructor, = (a for a in self.bundle.affiliations if a.person_id == review.FRANCIS)
        self.assertEqual(("professional_affiliation", "medium", "publish_qualified", "temporal_relation_uncertain"),
                         (instructor.relationship_type, instructor.claim_confidence, instructor.publication_status, instructor.pre_oss_temporal_basis))
        self.assertFalse(any(a.last_civilian_pre_service or a.immediate_pre_oss for a in self.bundle.affiliations))
