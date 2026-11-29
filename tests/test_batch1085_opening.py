import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1085_opening_bundle as review


class Page175OpeningTest(unittest.TestCase):
    def test_bounded_replay_and_separate_duplicate_dispositions(self):
        data = review.build_bundle()
        self.assertEqual(data, json.loads(review.OUTPUT.read_bytes()))
        batch = EvidenceBundle.model_validate(data)
        self.assertEqual(len({a.person_id for a in batch.research_attempts}), 11)
        self.assertEqual(Counter(p.research_status for p in batch.person_updates),
                         {"occupation_only_found": 6, "needs_identity_review": 4, "requires_archival_review": 1})
        self.assertTrue(all(a.employer_name_status is None and not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in batch.affiliations))
        withheld = {person_id for _, person_id in review.KERMITS}
        withheld.update(r[1] for r in review.HELD)
        self.assertTrue(withheld.isdisjoint(c.person_id for c in batch.claims))
        self.assertTrue(all(p.manual_review_required for p in batch.person_updates if p.person_id in withheld))
        archibald, = [c for c in batch.claims if c.person_id == review.ARCHIBALD[0]]
        self.assertEqual(archibald.claim_type, "identity")
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 7, "plausible": 2})
