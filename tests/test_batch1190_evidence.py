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

    def test_full_page_closeout_and_no_employer_inferred_from_law_or_patent(self):
        stages = [bundle(s) for s in ("livingston", "army", "closeout")]
        rows = [r for b in stages for r in b.research_attempts]
        self.assertEqual(len({r.person_id for r in rows}), 45)
        self.assertEqual(Counter(r.attempt_number for r in rows), {1: 45})
        closeout = stages[-1]
        self.assertEqual(Counter(c.claim_confidence for c in closeout.claims), {"high": 3, "medium": 2})
        law, = [a for a in closeout.affiliations if a.role_title == "New York lawyer"]
        self.assertEqual(law.employer_name_status, "unnamed")
        self.assertIsNone(law.organization_key)
        french, = [a for a in closeout.affiliations if a.role_title == "French Army officer, Russian Section"]
        self.assertEqual(french.relationship_type, "military_assignment")
        self.assertIsNone(french.employer_name_status)
        patent, = [a for a in closeout.affiliations if "patent inventor" in a.role_title]
        self.assertEqual(patent.publication_status, "publish_qualified")
        self.assertEqual(patent.relationship_type, "unknown")
        self.assertTrue(all(not a.immediate_pre_oss for a in closeout.affiliations))
