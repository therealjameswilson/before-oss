import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1084_opening_bundle as opening
from scripts import generate_batch1084_page174_bundle as review


class Page174ReviewTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.batch = EvidenceBundle.model_validate(raw)

    def test_replay_has_the_remaining_32_distinct_first_reviews(self):
        first_reviews = {a.person_id for a in self.batch.research_attempts}
        self.assertEqual(len(first_reviews), 32)
        self.assertTrue(first_reviews.isdisjoint(a["person_id"] for a in opening.build_bundle()["research_attempts"]))
        self.assertEqual(Counter(p.research_status for p in self.batch.person_updates),
                         {"verified_employer_found": 1, "requires_archival_review": 10, "needs_identity_review": 21})

    def test_goodpasture_government_predecessor_and_last_civilian_job_not_conflated(self):
        wra, = [a for a in self.batch.affiliations if a.immediate_pre_oss]
        elko, = [a for a in self.batch.affiliations if a.last_civilian_pre_service]
        self.assertEqual((wra.organization_key, wra.relationship_type, wra.pre_oss_temporal_basis),
                         ("wra", "government_assignment", "explicit_immediate"))
        self.assertEqual((elko.organization_key, elko.relationship_type, elko.employer_name_status), ("elko", "employment", "named"))
        self.assertIsNone(elko.end_date)
        self.assertIn("January or February", elko.date_precision)
        self.assertEqual({a.relationship_type for a in self.batch.affiliations if a.organization_key == "ou"}, {"student", "employment"})

    def test_candidate_conflicts_have_no_claims_or_unconfirmed_aliases(self):
        self.assertEqual({c.person_id for c in self.batch.claims}, {review.ANN})
        self.assertTrue(all(p.name_variants is None for p in self.batch.person_updates if p.person_id != review.ANN))
        self.assertTrue(all(len(c.sources) >= 3 for c in self.batch.claims))
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"plausible": 3, "rejected": 1})
