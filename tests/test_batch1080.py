import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1080_page170_bundle as review


class Page170ReviewTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.cohort = EvidenceBundle.model_validate(raw)

    def test_replay_covers_34_remaining_cases_including_a_prior_adapter_case(self):
        attempts = self.cohort.research_attempts
        self.assertEqual(len({attempt.person_id for attempt in attempts}), 34)
        self.assertEqual(Counter(attempt.attempt_number for attempt in attempts), {1: 33, 16: 1})

    def test_civilian_and_military_pathways_and_qualified_candidate(self):
        ginke = review.ROWS[7][0]
        self.assertEqual(
            {(a.relationship_type, a.immediate_pre_oss, a.last_civilian_pre_service) for a in self.cohort.affiliations if a.person_id == ginke},
            {("military_assignment", True, False), ("employment", False, True), ("employment", False, False)},
        )
        glander, = [a for a in self.cohort.affiliations if a.person_id == review.ROWS[40][0]]
        self.assertEqual((glander.identity_confidence, glander.publication_status), ("probable", "publish_qualified"))

    def test_shared_and_same_name_candidates_are_not_merged(self):
        outcomes = {entry.person_id: entry.research_status for entry in self.cohort.person_updates}
        self.assertNotEqual(outcomes[review.ROWS[32][0]], outcomes[review.ROWS[33][0]])
        withheld = {review.ROWS[n][0] for n in (2, 3, 27, 32, 33, 43)}
        self.assertTrue(withheld.isdisjoint(a.person_id for a in self.cohort.affiliations))
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 1, "plausible": 3, "rejected": 1})
