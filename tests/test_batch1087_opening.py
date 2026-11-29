import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1087_opening_bundle as review


class Page177OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.batch = EvidenceBundle.model_validate(raw)

    def test_distinct_first_reviews(self):
        self.assertEqual(len({a.person_id for a in self.batch.research_attempts}), 10)
        self.assertTrue(all(a.attempt_number == 1 for a in self.batch.research_attempts))
        self.assertEqual(Counter(p.research_status for p in self.batch.person_updates),
                         {"needs_identity_review": 2, "needs_temporal_review": 1,
                          "requires_archival_review": 1, "occupation_only_found": 5,
                          "documented_prewar_employer_found": 1})

    def test_grace_employers_and_government_assignments_separate(self):
        grace = {a.key.removeprefix(review.P): a for a in self.batch.affiliations if a.person_id == review.GRACE}
        self.assertEqual({key for key, a in grace.items() if a.relationship_type == "employment"}, {"met", "brearley"})
        self.assertEqual(grace["agora-role"].relationship_type, "professional_affiliation")
        self.assertEqual(grace["state-role"].relationship_type, "government_assignment")
        self.assertEqual(grace["eritrea"].publication_status, "publish_qualified")
        self.assertIsNone(grace["eritrea"].organization_key)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in grace.values()))

    def test_army_acceptance_does_not_imply_occupation_publication(self):
        with review.DECISIONS.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r["target_id"] for r in rows}, {row[4] for row in review.ARMY})
        self.assertEqual({r["decision"] for r in rows}, {"accepted"})
        army = {a.key.removeprefix(review.P): a for a in self.batch.affiliations if a.key.startswith(review.P + "army-")}
        self.assertNotIn("army-8", army)
        self.assertNotIn("army-18", army)
        self.assertEqual(army["army-13"].relationship_type, "student")
        self.assertTrue(all(a.organization_key is None and a.publication_status == "publish_qualified" for a in army.values()))
