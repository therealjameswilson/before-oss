import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1081_page171_bundle as review


class Page171ReviewTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.cohort = EvidenceBundle.model_validate(raw)

    def test_replay_and_army_decisions(self):
        attempts = self.cohort.research_attempts
        self.assertEqual(len({attempt.person_id for attempt in attempts}), 37)
        self.assertTrue(all(a.attempt_number == 1 for a in attempts))
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 8, "plausible": 1})

    def test_direct_transfer_is_not_an_employer(self):
        immediate, = [a for a in self.cohort.affiliations if a.immediate_pre_oss]
        self.assertEqual(immediate.person_id, review.ROWS[6][0])
        self.assertEqual(immediate.relationship_type, "military_assignment")
        self.assertEqual(immediate.pre_oss_temporal_basis, "explicit_immediate")
        self.assertIsNone(immediate.employer_name_status)

    def test_chronology_limits_and_historical_relationships(self):
        affs = self.cohort.affiliations
        glassmeyer, = [a for a in affs if a.person_id == review.ROWS[8][0]]
        self.assertEqual((glassmeyer.relationship_type, glassmeyer.organization_name_as_found), ("student", "Princeton University"))
        glidden, = [a for a in affs if a.person_id == review.ROWS[33][0]]
        self.assertEqual((glidden.relationship_type, glidden.organization_name_as_found), ("professional_affiliation", "Institute for Advanced Study"))
        self.assertTrue(any(a.relationship_type == "self_employment" and a.person_id == review.ROWS[32][0] for a in affs))
        withheld = {review.ROWS[n][0] for n in (11, 12, 13, 15, 16, 22, 27, 45)}
        self.assertTrue(withheld.isdisjoint(a.person_id for a in affs))
