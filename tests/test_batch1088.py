import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1088_opening_bundle as opening
from scripts import generate_batch1088_page178_bundle as review


class Page178ClosingTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_first_reviews_cover_exactly_the_printed_rows(self):
        attempts = [*opening.build_bundle()["research_attempts"], *review.build_bundle()["research_attempts"]]
        self.assertEqual({int(a["key"].rsplit("-", 1)[1]) for a in attempts}, set(range(1, 47)))
        self.assertEqual(len({a["person_id"] for a in attempts}), 46)
        self.assertTrue(all(a["attempt_number"] == 1 for a in attempts))

    def test_parallel_army_occurrences_do_not_repeat_claims(self):
        with review.DECISIONS.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 7)
        self.assertEqual(len({r["target_id"] for r in rows}), 7)
        self.assertTrue(all(r["decision"] == "accepted" for r in rows))
        self.assertEqual(Counter(a.key for a in self.bundle.affiliations if a.key.startswith(review.P + "army-")),
                         {review.P + f"army-{row[0]}": 1 for row in review.ARMY})

    def test_graveson_civilian_and_military_roles_do_not_conflate(self):
        roles = {a.key.removeprefix(review.P): a for a in self.bundle.affiliations if a.person_id == review.GRAVESON}
        self.assertEqual({key for key, a in roles.items() if a.last_civilian_pre_service}, {"western"})
        self.assertEqual(roles["western"].publication_status, "publish_qualified")
        self.assertEqual(roles["district"].relationship_type, "military_assignment")
        self.assertEqual(roles["district"].pre_oss_temporal_basis, "probable_immediate")
        self.assertEqual(roles["reserve"].pre_oss_temporal_basis, "documented_prewar")
        self.assertFalse(any(a.immediate_pre_oss for a in roles.values()))

    def test_gray_observed_role_not_explicit_transfer(self):
        affiliation = next(a for a in self.bundle.affiliations if a.person_id == review.GRAY)
        self.assertIn("May 1, 1943", affiliation.date_precision)
        self.assertEqual(affiliation.relationship_type, "military_assignment")
        self.assertEqual(affiliation.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertFalse(affiliation.immediate_pre_oss)

    def test_unlinked_candidates_remain_unassigned(self):
        for row in (2, 23, 27, 34, 44):
            person = next(a.person_id for a in self.bundle.research_attempts if a.key == review.P + f"review-{row}")
            self.assertFalse(any(a.person_id == person for a in self.bundle.claims))
