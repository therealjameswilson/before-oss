import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1088_opening_bundle as review


class Page178OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_distinct_first_reviews(self):
        self.assertEqual(len({attempt.person_id for attempt in self.bundle.research_attempts}), 11)
        self.assertTrue(all(attempt.attempt_number == 1 for attempt in self.bundle.research_attempts))
        self.assertEqual(Counter(p.research_status for p in self.bundle.person_updates),
                         {"documented_prewar_employer_found": 1, "needs_temporal_review": 2, "occupation_only_found": 8})

    def test_wpa_employment_does_not_override_army_observation_or_imply_direct_transfer(self):
        rows = {a.key.removeprefix(review.P): a for a in self.bundle.affiliations if a.person_id == review.GRANINGER}
        self.assertEqual(rows["wpa"].relationship_type, "employment")
        self.assertEqual(rows["wpa"].employer_name_status, "named")
        self.assertEqual(rows["army-3"].relationship_type, "unknown")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_army_roles_and_students_are_not_employees(self):
        with review.DECISIONS.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r["target_id"] for r in rows}, {a[4] for a in review.ARMY})
        self.assertEqual({r["decision"] for r in rows}, {"accepted"})
        self.assertEqual(sum(a.relationship_type == "student" for a in self.bundle.affiliations), 5)
        self.assertEqual(sum(a.relationship_type == "military_assignment" for a in self.bundle.affiliations), 2)
        self.assertTrue(all(a.organization_key is None for a in self.bundle.affiliations
                            if a.relationship_type in ("unknown", "student")))
