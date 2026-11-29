import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1082_page172_bundle as review


class Page172ReviewTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.cohort = EvidenceBundle.model_validate(raw)

    def test_replay_has_all_32_remaining_first_reviews(self):
        attempts = self.cohort.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}), 32)
        self.assertTrue(all(a.attempt_number == 1 for a in attempts))

    def test_music_credits_do_not_make_sponsor_or_studio_an_employer(self):
        music = [a for a in self.cohort.affiliations if a.person_id == review.ROWS[28][0]]
        self.assertEqual(len(music), 3)
        self.assertTrue(all(a.relationship_type == "professional_affiliation" and a.employer_name_status is None for a in music))
        program, = [a for a in music if a.organization_name_as_found == "Musical Pictures"]
        self.assertEqual((program.claim_confidence, program.pre_oss_temporal_basis), ("medium", "temporal_relation_uncertain"))

    def test_qualified_match_and_withheld_army_fields(self):
        usda, = [a for a in self.cohort.affiliations if a.person_id == review.ROWS[29][0]]
        self.assertEqual((usda.identity_confidence, usda.publication_status), ("probable", "publish_qualified"))
        withheld = {review.ROWS[n][0] for n in (7, 9, 16, 42)}
        self.assertTrue(withheld.isdisjoint(a.person_id for a in self.cohort.affiliations))
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 1, "plausible": 2})
