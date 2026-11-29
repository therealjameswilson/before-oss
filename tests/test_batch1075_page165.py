import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1075_page165_bundle import DECISIONS, OUTPUT, P, ROWS, build_bundle


class Page165Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_first_reviews_and_separate_follow_up(self):
        first = [a for a in self.bundle.research_attempts if a.attempt_number == 1]
        self.assertEqual(len(first), 41)
        self.assertEqual(set(ROWS), set(range(1, 47)) - {5, 11, 12, 46})
        self.assertEqual({a.person_id for a in first}, {ROWS[n][0] for n in ROWS if n != 31})
        follow_up, = [a for a in self.bundle.research_attempts if a.attempt_number == 2]
        self.assertEqual(follow_up.person_id, ROWS[31][0])
        self.assertNotIn(follow_up.person_id, {p.person_id for p in self.bundle.person_updates})

    def test_conflicts_and_unknown_code_do_not_transfer_occupations(self):
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            counts = Counter(row["decision"] for row in csv.DictReader(handle))
        self.assertEqual(counts, {"accepted": 15, "conflicting": 2})
        self.assertTrue({ROWS[n][0] for n in (3, 38, 43, 44)}.isdisjoint(a.person_id for a in self.bundle.affiliations))
        ray, = [c for c in self.bundle.claims if c.key == P + "georges-conflict"]
        self.assertEqual(ray.publication_status, "conflicting")
        self.assertIn("Isisdoros Georgitsis", ray.claim_text)

    def test_occupations_are_not_named_jobs_or_immediate_predecessors(self):
        self.assertEqual(len(self.bundle.affiliations), 14)
        for a in self.bundle.affiliations:
            self.assertIn(a.relationship_type, {"student", "unknown"})
            self.assertEqual(a.claim_confidence, "medium")
            self.assertIsNone(a.organization_key)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            self.assertEqual(a.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertTrue(all(any(s.support_type == "supports" for s in c.sources) for c in self.bundle.claims))
        self.assertTrue(all(len(c.sources) == len({s.source_key for s in c.sources}) for c in self.bundle.claims))
