"""Check release bundle invariants for repeated filings and chronology."""
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

ROOT = Path(__file__).resolve().parents[1] / "research"


class Page267EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.army = EvidenceBundle.model_validate_json(
            (ROOT / "evidence-page267-army_batch-1177_2026-11-30.json").read_text(encoding="utf-8")
        )
        cls.documentary = EvidenceBundle.model_validate_json(
            (ROOT / "evidence-page267-documentary_batch-1177_2026-11-30.json").read_text(encoding="utf-8")
        )

    def test_repeat_filing_keeps_both_locators_and_only_one_claim(self):
        self.assertEqual(len(self.army.research_attempts), 14)
        claim, = [c for c in self.army.claims if "rows 4–5" in (c.sources[0].locator_override or "")]
        self.assertEqual(sum(c.person_id == claim.person_id for c in self.army.claims), 1)
        self.assertEqual(sum(a.person_id == claim.person_id for a in self.army.research_attempts), 1)
        self.assertEqual(len({a.person_id for a in self.army.research_attempts}), 14)
        with (ROOT / "army_review_decisions_2026-11-30_batch1177_page267_army.csv").open(
            encoding="utf-8", newline=""
        ) as handle:
            decisions = list(csv.DictReader(handle))
        self.assertEqual(len(decisions), 15)
        self.assertEqual(len({r["target_id"] for r in decisions}), 15)

    def test_conflicting_person_gets_no_work_category(self):
        attempt, = [a for a in self.army.research_attempts if str(a.key).endswith("-46")]
        self.assertFalse(any(c.person_id == attempt.person_id for c in self.army.claims))
        update, = [u for u in self.army.person_updates if u.person_id == attempt.person_id]
        self.assertEqual(update.research_status, "conflicting_sources")

    def test_school_and_adaptation_are_not_employers(self):
        self.assertEqual(len(self.documentary.affiliations), 3)
        self.assertEqual(
            sorted(a.relationship_type for a in self.documentary.affiliations),
            ["professional_affiliation", "student", "student"],
        )
        for a in self.documentary.affiliations:
            self.assertFalse(a.immediate_pre_oss)
            self.assertFalse(a.last_civilian_pre_service)
            self.assertIsNone(a.employer_name_status)
