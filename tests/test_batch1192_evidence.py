"""Protect earlier work from later Army dates and unresolved duplicate leads."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(stage):
    return EvidenceBundle.model_validate_json(
        (RESEARCH/f"evidence-page282-{stage}_batch-1192_2026-12-01.json").read_text(encoding="utf-8"))


class Page282OpeningTests(unittest.TestCase):
    def test_only_dated_army_categories_are_supported_by_the_army_opening(self):
        b = bundle("army")
        self.assertEqual(Counter(a.attempt_number for a in b.research_attempts), {1:12})
        self.assertEqual(Counter(a.claim_confidence for a in b.affiliations), {"high":3,"medium":1})
        late, = [a for a in b.research_attempts if "Joseph A Lonie" in a.query_text]
        self.assertIn("November 1945", late.next_action)
        self.assertTrue(all(a.person_id != late.person_id and a.employer_name_status is None
                            for a in b.affiliations))
        with (RESEARCH/"army_review_decisions_2026-12-01_batch1192_page282_army.csv").open(
            encoding="utf-8", newline=""
        ) as f:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(f)),
                             {"accepted":5,"plausible":7})

    def test_qualified_oil_lead_gives_neither_filing_an_employer(self):
        b = bundle("loofbourow")
        self.assertEqual(Counter(a.attempt_number for a in b.research_attempts), {1:2})
        self.assertEqual(len({p.person_id for p in b.person_updates}), 2)
        self.assertTrue(all(p.identity_status == "ambiguous" and p.manual_review_required
                            for p in b.person_updates))
        self.assertFalse(b.affiliations or b.claims or b.organizations)
