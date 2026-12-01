"""Keep after-discovery reviews, employers, and school attendance distinct."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class Page281DocumentaryTests(unittest.TestCase):
    def test_council_is_an_employer_but_harvard_is_not(self):
        b = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page281-documentary_batch-1191_2026-12-01.json").read_text(encoding="utf-8")
        )
        self.assertEqual(Counter(a.attempt_number for a in b.research_attempts), {2: 2})
        council, = [o for o in b.organizations if "American Council" in o.canonical_name]
        self.assertEqual(council.parent_organization_id, "b7b7e9f6-50fa-56a8-8fad-a6eec01b7cac")
        periods = [a for a in b.affiliations if a.organization_key == council.key]
        self.assertEqual([(a.start_date, a.end_date, a.employer_name_status) for a in periods],
                         [("1935", "1940", "named"), ("1941", "1943", "named")])
        student, = [a for a in b.affiliations if a.relationship_type == "student"]
        self.assertIsNone(student.employer_name_status)
        factory, = [a for a in b.affiliations if a.role_title == "Summer factory worker"]
        self.assertEqual(factory.employer_name_status, "unnamed")
        self.assertIsNone(factory.organization_key)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in b.affiliations))

    def test_manual_reviews_cover_every_row_and_preserve_loftfield_chronology(self):
        research = [
            EvidenceBundle.model_validate_json(
                (RESEARCH/f"evidence-page281-{stage}_batch-1191_2026-12-01.json").read_text(encoding="utf-8")
            )
            for stage in ("documentary", "army", "closeout")
        ]
        attempts = [a for b in research for a in b.research_attempts]
        self.assertEqual(len({a.person_id for a in attempts}), 46)
        self.assertEqual(Counter(a.attempt_number for a in attempts), {2: 46, 3: 1})
        loftfield, = (a for a in attempts if a.attempt_number == 3)
        self.assertTrue(all(a.person_id != loftfield.person_id for a in research[1].affiliations))
        self.assertIn("1944", loftfield.next_action)
        self.assertIn("1945", loftfield.next_action)
        with (RESEARCH/"army_review_decisions_2026-12-01_batch1191_page281_army.csv").open(
            encoding="utf-8", newline=""
        ) as f:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(f)),
                             {"accepted":11, "plausible":5, "rejected":2})
