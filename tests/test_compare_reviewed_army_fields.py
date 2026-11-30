import json
import sqlite3
import unittest
from pathlib import Path
from unittest.mock import patch

from oss_research.sources.army_bulk import Candidate
from scripts.compare_reviewed_army_fields import compare, plan


class ArmyReviewComparisonTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE source_records (source_record_id, source_page, source_row_number,
                last_name, first_name, middle_name_or_initial, serial_number_normalized);
            CREATE TABLE person_source_links (person_id, source_record_id);
        """)
        self.db.executemany("INSERT INTO source_records VALUES (?, ?, ?, ?, ?, ?, ?)", [
            ("short", 10, 1, "Fixture", "Given", None, "1234567"),
            ("exact", 11, 1, "Another", "Given", None, "01234567"),
            ("malformed", 10, 2, "No", "Repair", None, "123456789"),
        ])
        self.db.executemany("INSERT INTO person_source_links VALUES (?, ?)", [
            ("person-a", "short"), ("person-b", "exact"), ("person-c", "malformed"),
        ])

    def test_eligibility_is_explicit_and_collision_includes_other_pages(self):
        self.assertEqual(plan(self.db, 10, 10, False), ({}, {}))
        entries, report = plan(self.db, 10, 10, True)
        self.assertEqual(len(entries), 1)
        self.assertEqual(len(report), 1)
        self.assertTrue(report["short", "person-a"]["shared_identifier"])
        self.assertEqual(self.db.execute(
            "SELECT serial_number_normalized FROM source_records WHERE source_record_id='short'"
        ).fetchone()[0], "1234567")
        with self.assertRaises(ValueError):
            plan(self.db, 10, 35, False)

    def test_comparison_output_omits_identifiers_and_unmatched_names(self):
        candidate = Candidate("person-a", "short", 17, "Fixture Given", "Unrelated Private",
                              "name_conflict", True, "010142", "PVT", "001")
        with patch("scripts.compare_reviewed_army_fields._verified_scan",
                   return_value=([candidate], 999, "digest", {})):
            report = compare(self.db, Path("unused"), 10, 10, True)
        blob = json.dumps(report)
        self.assertNotIn("1234567", blob)
        self.assertNotIn("Unrelated Private", blob)
        self.assertEqual(report["rows"][0]["matches"][0]["name_conflict_class"], "substantive_name_difference")
        self.assertEqual(report["counters"]["seven_digit_zero_padded_lead_rows_with_hits"], 1)
        self.assertEqual(self.db.total_changes, 6)


if __name__ == "__main__":
    unittest.main()
