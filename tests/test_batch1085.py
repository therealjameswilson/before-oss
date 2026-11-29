import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1085_opening_bundle as opening
from scripts import generate_batch1085_page175_bundle as review


class Page175ReviewTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.batch = EvidenceBundle.model_validate(raw)

    def test_first_reviews_are_unique_and_disjoint(self):
        people = {a.person_id for a in self.batch.research_attempts}
        self.assertEqual(len(people), 35)
        self.assertTrue(people.isdisjoint(a["person_id"] for a in opening.build_bundle()["research_attempts"]))
        self.assertEqual(Counter(p.research_status for p in self.batch.person_updates),
                         {"needs_identity_review": 23, "requires_archival_review": 10, "verified_employer_found": 1,
                          "documented_prewar_employer_found": 1})

    def test_cited_employers_and_timing_are_kept_distinct(self):
        self.assertEqual(len(self.batch.affiliations), 2)
        gore, gorin = self.batch.affiliations
        self.assertEqual((gore.person_id, gore.last_civilian_pre_service, gore.start_date, gore.end_date),
                         (review.GORE, True, "1935", None))
        self.assertEqual((gorin.person_id, gorin.last_civilian_pre_service, gorin.pre_oss_temporal_basis),
                         (review.GORIN, False, "documented_prewar"))
        self.assertTrue(all(not a.immediate_pre_oss and a.employer_name_status == "named" for a in self.batch.affiliations))
        self.assertTrue(all(any(s.support_type == "supports" for s in c.sources) for c in self.batch.claims))

    def test_provisional_consul_is_not_published_and_source_spelling_is_preserved(self):
        goold = "658ec7c5-f4b6-52b4-97db-7f519e8bd66a"
        unresolved, = [p for p in self.batch.person_updates if p.person_id == goold]
        self.assertEqual((unresolved.identity_status, unresolved.research_status), ("probable", "needs_identity_review"))
        self.assertNotIn(goold, {c.person_id for c in self.batch.claims})
        gore, = [p for p in self.batch.person_updates if p.person_id == review.GORE]
        self.assertEqual(gore.name_variants, ["Philip Larner Gore"])
