import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1087_opening_bundle as opening
from scripts import generate_batch1087_page177_bundle as close


class Page177ClosingTest(unittest.TestCase):
    def setUp(self):
        raw = close.build_bundle()
        self.assertEqual(raw, json.loads(close.OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_page_has_one_saved_review_per_printed_row(self):
        attempts = [*opening.build_bundle()["research_attempts"], *close.build_bundle()["research_attempts"]]
        self.assertEqual({int(a["key"].split("-")[-1]) for a in attempts}, set(range(1, 47)))
        self.assertEqual(len({a["person_id"] for a in attempts}), 46)
        self.assertTrue(all(a["attempt_number"] == 1 for a in attempts))

    def test_wartime_code_claims_are_never_employers(self):
        self.assertEqual(len(self.bundle.claims), 5)
        self.assertEqual(Counter(a.claim_type for a in self.bundle.claims), {"occupation": 5})
        self.assertTrue(all(a.organization_key is None and a.publication_status == "publish_qualified"
                            and a.pre_oss_temporal_basis == "temporal_relation_uncertain"
                            for a in self.bundle.affiliations))
        self.assertNotIn(close.P + "army-21", {a.key for a in self.bundle.affiliations})

    def test_unconfirmed_leads_remain_unassigned(self):
        for row in (6, 7, 9, 45):
            attempt = next(a for a in self.bundle.research_attempts if a.key == close.P + f"review-{row}")
            self.assertIn("https://", attempt.research_notes)
            self.assertFalse(any(a.person_id == attempt.person_id for a in self.bundle.claims))

    def test_identity_decisions_cover_all_six_candidates(self):
        with close.DECISIONS.open(newline="", encoding="utf-8") as f:
            reviewed = list(csv.DictReader(f))
        self.assertEqual({r["target_id"] for r in reviewed}, {r[4] for r in close.ARMY})
        self.assertTrue(all(r["decision"] == "accepted" for r in reviewed))
