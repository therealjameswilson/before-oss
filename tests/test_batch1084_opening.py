import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1084_opening_bundle as review


class Page174OpeningTest(unittest.TestCase):
    def test_replay_and_postwar_exclusion(self):
        bundle = review.build_bundle()
        self.assertEqual(bundle, json.loads(review.OUTPUT.read_bytes()))
        cohort = EvidenceBundle.model_validate(bundle)
        self.assertEqual(len({a.person_id for a in cohort.research_attempts}), 12)
        self.assertEqual(Counter(p.research_status for p in cohort.person_updates),
                         {"occupation_only_found": 10, "needs_temporal_review": 1, "needs_identity_review": 1})
        self.assertEqual(Counter(a.relationship_type for a in cohort.affiliations), {"unknown": 7, "student": 3})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service and a.employer_name_status is None
                            for a in cohort.affiliations))
        gombeda, = [c for c in cohort.claims if c.person_id == review.GOMBEDA[0]]
        self.assertEqual(gombeda.claim_type, "identity")
        self.assertIsNone(gombeda.affiliation_key)
        self.assertIn("after OSS closed", gombeda.temporal_assessment)
        self.assertNotIn(review.GOODFRIEND, {c.person_id for c in cohort.claims})
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 11})
