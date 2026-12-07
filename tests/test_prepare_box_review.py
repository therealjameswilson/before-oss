import json
from pathlib import Path
import sqlite3
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from oss_research.sources.army_name_leads import NameLead, NameProbeResult
from scripts.prepare_box_review import worksheet


class WorksheetTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE source_records (source_page, source_row_number, display_name, source_record_id,
                last_name, first_name, middle_name_or_initial, suffix, serial_number_normalized, box_number);
            CREATE TABLE person_source_links (source_record_id, person_id);
            CREATE TABLE person_entities (person_id, identity_status, research_status, research_attempt_number);
            INSERT INTO source_records VALUES (12,7,'Alex Q Example','r1','Example','Alex','Q',NULL,'12345678',779);
            INSERT INTO source_records VALUES (12,8,'Alex Q Example','r2','Example','Alex','Q',NULL,'87654321',779);
            INSERT INTO person_source_links VALUES ('r1','person_a'),('r2','person_b');
            INSERT INTO person_entities VALUES ('person_a','high_confidence','occupation_only_found',1),
                ('person_b','ambiguous','needs_identity_review',1);
        """)

    def test_retains_both_rows_but_no_protected_data_or_person_keys(self):
        cards = [SimpleNamespace(source_record_id="r1",person_id="person_a",
            alignment="name_agrees",entry_date_code="120443",occupation_code="992",card_layout="enlistment")]
        literal = NameLead("EXAMPLE ALEX Q","120443","enlistment","1","20","992",0)
        with patch("scripts.prepare_box_review._verified_scan",return_value=(cards,0,"",{})), \
             patch("scripts.prepare_box_review.scan_name_leads_bounded",return_value={
                 (12,7):NameProbeResult((literal,),False),(12,8):NameProbeResult((),True)}):
            result = worksheet(self.db,Path("unused.zip"),779)
        self.assertEqual([x["row"] for x in result],[7,8])
        self.assertEqual(result[0]["exact"],[["name_agrees","1943-04-12","992","enlistment"]])
        self.assertEqual(result[0]["literal"],[["1943-04-12","992","enlistment"]])
        self.assertTrue(result[1]["saturated"])
        self.assertEqual(result[1]["exact"],[])
        for prohibited in ("12345678","87654321","person_a","person_b","protected_field"):
            self.assertNotIn(prohibited,json.dumps(result))

    def test_missing_link_fails_before_reading_archive(self):
        self.db.execute("DELETE FROM person_source_links WHERE source_record_id='r2'")
        with self.assertRaisesRegex(ValueError,"individually linked source rows"):
            worksheet(self.db,Path("no-archive.zip"),779)

    def test_keeps_bounded_cards_with_invalid_dates_without_guessing_or_printing_code(self):
        cards = [SimpleNamespace(source_record_id="r1",person_id="person_a",
            alignment="name_agrees",entry_date_code="010149",occupation_code="992",card_layout="enlistment")]
        literal = NameLead("EXAMPLE ALEX Q","310244","enlistment","1","20","992",0)
        with patch("scripts.prepare_box_review._verified_scan",return_value=(cards,0,"",{})), \
             patch("scripts.prepare_box_review.scan_name_leads_bounded",return_value={
                 (12,7):NameProbeResult((literal,),False)}):
            result = worksheet(self.db,Path("unused.zip"),779)
        self.assertEqual(result[0]["exact"],[["name_agrees",None,"992","enlistment"]])
        self.assertEqual(result[0]["literal"],[[None,"992","enlistment"]])
        self.assertEqual(result[0]["undated_exact_cards"],1)
        self.assertEqual(result[0]["undated_literal_cards"],1)
        self.assertEqual(result[1]["undated_literal_cards"],0)
        self.assertNotIn("010149",json.dumps(result))
        self.assertNotIn("310244",json.dumps(result))
