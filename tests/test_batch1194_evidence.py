"""Protect the military, civilian and education boundaries for page 284."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

PATH = Path(__file__).resolve().parents[1] / "research/evidence-page284-documentary_batch-1194_2026-12-01.json"


class Page284DocumentaryTests(unittest.TestCase):
    def test_documentary_first_reviews_have_two_named_employers(self):
        b = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        self.assertEqual(Counter(a.attempt_number for a in b.research_attempts),{1:3})
        self.assertEqual(Counter(a.claim_confidence for a in b.affiliations),{"high":10})
        self.assertEqual({a.organization_name_as_found for a in b.affiliations
                          if a.employer_name_status=="named"},
                         {"Wah Chang Trading Corporation","West Junior High School in Madison"})
        self.assertTrue(all(a.sources for a in b.claims))

    def test_lowe_last_civilian_employer_is_not_immediate_pre_oss(self):
        b = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        last, = [a for a in b.affiliations if a.last_civilian_pre_service]
        self.assertEqual(last.organization_name_as_found,"Wah Chang Trading Corporation")
        self.assertFalse(last.immediate_pre_oss)
        self.assertTrue(all(a.employer_name_status is None for a in b.affiliations
                            if a.relationship_type in {"student","professional_affiliation","military_assignment"}))

    def test_full_page_keeps_documentary_outcomes_and_records_conflicts(self):
        bundles = [EvidenceBundle.model_validate_json(
            PATH.with_name(f"evidence-page284-{stage}_batch-1194_2026-12-01.json").read_text(encoding="utf-8"))
            for stage in ("documentary","army","closeout")]
        attempts = [a for b in bundles for a in b.research_attempts]
        self.assertEqual(Counter(a.attempt_number for a in attempts), {1:44,2:2})
        self.assertEqual(len({a.person_id for a in attempts}), 44)
        self.assertEqual(Counter(a.claim_confidence for b in bundles for a in b.affiliations),
                         {"high":11,"medium":6})
        followups = {a.person_id for a in bundles[1].research_attempts if a.attempt_number==2}
        self.assertFalse(followups & {u.person_id for u in bundles[1].person_updates})
        self.assertFalse(followups & {a.person_id for a in bundles[1].affiliations})
        with PATH.with_name("army_review_decisions_2026-12-01_batch1194_page284_army.csv").open(
            encoding="utf-8",newline=""
        ) as f:
            self.assertEqual(Counter(a["decision"] for a in csv.DictReader(f)),
                             {"accepted":10,"plausible":7,"rejected":2})

    def test_the_railroad_retirement_board_is_a_lead_only(self):
        b = EvidenceBundle.model_validate_json(
            PATH.with_name("evidence-page284-closeout_batch-1194_2026-12-01.json").read_text(encoding="utf-8"))
        review, = [a for a in b.research_attempts if "Leo Loxterkamp" in a.query_text]
        self.assertIn("Railroad Retirement Board",review.research_notes)
        self.assertFalse(b.organizations or b.affiliations or b.claims)
