import csv
import json
import re
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1096_page186_closing as closing
from scripts import generate_batch1096_page186_opening as opening


class Page186ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(closing.build_bundle())

    def test_reproducible_and_complete_page_without_merges(self):
        self.assertEqual(closing.build_bundle(), json.loads(closing.OUTPUT.read_text(encoding="utf-8")))
        items = self.bundle.research_attempts
        self.assertEqual(len({item.person_id for item in items}), 40)
        end_rows = {int(re.search(r"186/(\d+):", item.query_text)[1]) for item in items}
        start_rows = {int(re.search(r"186/(\d+):", item["query_text"])[1]) for item in opening.build_bundle()["research_attempts"]}
        self.assertFalse(end_rows & start_rows)
        self.assertEqual(end_rows | start_rows, set(range(1, 47)))

    def test_guynup_preserves_both_observations_and_separate_training(self):
        result = [item for item in self.bundle.affiliations if item.person_id == closing.GUYNUP]
        self.assertEqual({item.role_title for item in result}, {
            "attendant in a hospital or other institution, not elsewhere classified", "truck driver", "Army basic trainee",
        })
        self.assertFalse(any(item.immediate_pre_oss or item.last_civilian_pre_service for item in result))
        self.assertFalse(any(item.relationship_type == "employment" for item in result))

    def test_distinct_spelling_decisions_underlie_occupation_publication(self):
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(sum(row["decision"] == "conflicting" for row in decisions), 3)
        self.assertEqual(sum(row["decision"] == "accepted" for row in decisions), 5)
        pubs = {item.person_id for item in self.bundle.affiliations}
        self.assertTrue({closing.OTTO, closing.WALTER} <= pubs)
        self.assertFalse({closing.GUTTMAN, closing.GUY, closing.GERALD, closing.JULIUS, closing.HERBERT} & pubs)
        otto, = [p for p in self.bundle.person_updates if p.person_id == closing.OTTO]
        self.assertTrue(otto.manual_review_required)
