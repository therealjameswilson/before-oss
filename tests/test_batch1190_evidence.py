"""Test chronology and non-transfer of shared-field occupations."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(stage):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page280-{stage}_batch-1190_2026-12-01.json").read_text(encoding="utf-8")
    )


class Page280OpeningTests(unittest.TestCase):
    def test_municipal_assignment_and_earlier_private_employer_are_distinct(self):
        b = bundle("livingston")
        municipal, pathe = b.affiliations
        self.assertEqual((municipal.immediate_pre_oss, municipal.relationship_type,
                          municipal.pre_oss_temporal_basis),
                         (True, "government_assignment", "strongly_date_bounded"))
        self.assertEqual((pathe.role_title, pathe.employer_name_status, pathe.immediate_pre_oss),
                         ("Associate editor", "named", False))
        self.assertTrue(all(not a.last_civilian_pre_service for a in b.affiliations))

    def test_army_results_are_occupations_only_even_when_the_names_agree(self):
        b = bundle("army")
        self.assertEqual(Counter(r.attempt_number for r in b.research_attempts), {1: 11})
        holds = {u.person_id for u in b.person_updates if u.research_status == "needs_identity_review"}
        self.assertEqual(len(holds), 7)
        self.assertTrue(all(a.person_id not in holds and not a.employer_name_status
                            for a in b.affiliations))
        self.assertEqual(Counter(c.claim_confidence for c in b.claims), {"high": 1, "medium": 2})
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1190_page280_army.csv").open(
            encoding="utf-8", newline=""
        ) as f:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(f)),
                             {"accepted": 3, "plausible": 7, "rejected": 1})
