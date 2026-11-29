import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1083_opening_bundle as opening
from scripts import generate_batch1083_page173_bundle as review


class Page173ReviewTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.cohort = EvidenceBundle.model_validate(raw)

    def test_first_reviews_are_unique_and_disjoint_from_opening(self):
        attempts = self.cohort.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}), 33)
        self.assertTrue(all(a.attempt_number == 1 and a.sources_reviewed >= 1 for a in attempts))
        self.assertTrue({a.person_id for a in attempts}.isdisjoint(
            a["person_id"] for a in opening.build_bundle()["research_attempts"]))
        self.assertEqual(Counter(p.research_status for p in self.cohort.person_updates),
                         {"needs_identity_review": 17, "requires_archival_review": 9, "occupation_only_found": 7})

    def test_occupations_are_qualified_not_employers(self):
        self.assertEqual(len(self.cohort.affiliations), 7)
        self.assertEqual(len(self.cohort.claims), 7)
        for a in self.cohort.affiliations:
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            self.assertIsNone(a.employer_name_status)
            self.assertEqual((a.relationship_type, a.pre_oss_temporal_basis, a.publication_status),
                             ("unknown", "temporal_relation_uncertain", "publish_qualified"))
        self.assertTrue(all(len(c.sources) == 4 for c in self.cohort.claims))

    def test_damaged_surname_does_not_gain_an_occupation(self):
        isadore = "db5f68dc-7e97-5ff9-b1c9-a5b535a83f2e"
        self.assertNotIn(isadore, {c.person_id for c in self.cohort.claims})
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)),
                             {"accepted": 7, "plausible": 1})
