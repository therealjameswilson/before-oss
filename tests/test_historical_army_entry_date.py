import json
import unittest
from pathlib import Path

from oss_research.sources.army_bulk import historical_entry_date


class HistoricalArmyEntryDatesTest(unittest.TestCase):
    def test_explicit_twentieth_century_and_validate_real_dates(self):
        self.assertEqual("1941-07-14", historical_entry_date("140741"))
        self.assertEqual("1944-02-29", historical_entry_date("290244"))
        with self.assertRaises(ValueError):
            historical_entry_date("290243")
        with self.assertRaisesRegex(ValueError, "outside"):
            historical_entry_date("010149")

    def test_audited_page244_coded_claims_preserve_historical_years(self):
        root = Path(__file__).resolve().parents[1]
        bundle = json.loads((root / "research/evidence-page244-army_batch-1154_2026-11-30.json").read_text())
        occupations = {c["key"]: c["claim_text"] for c in bundle["claims"] if c["claim_type"] == "occupation"}
        self.assertEqual(4, len(occupations))
        for row, day in ((10, "1942-10-28"), (15, "1943-03-06"), (21, "1944-12-01"), (36, "1943-02-13")):
            self.assertIn(day, occupations[f"b1154-p244-army-{row}-category-claim"])
