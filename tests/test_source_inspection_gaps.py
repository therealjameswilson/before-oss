from contextlib import closing
import sqlite3
import unittest

from scripts.list_source_inspection_gaps import select_gaps


class SourceInspectionGapTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE research_attempts(person_id, outcome, sources_reviewed);
            CREATE TABLE entity_supersessions(superseded_person_id);
            CREATE TABLE person_entities(person_id, display_name, research_status, difficulty_tier, commissioned_officer);
            CREATE TABLE person_source_links(person_id, source_record_id);
            CREATE TABLE source_records(source_record_id, source_page, source_row_number, box_number);
            INSERT INTO person_entities VALUES
                ('lead','Lead','candidate_found',1,0), ('reject','Reject','no_reliable_result_after_protocol',3,1),
                ('planned','Planned','in_progress',3,NULL), ('checked','Checked','in_progress',4,1),
                ('old','Old','candidate_found',2,1);
            INSERT INTO entity_supersessions VALUES ('old');
            INSERT INTO research_attempts VALUES
                ('lead','candidate_found',0), ('lead','skipped_budget',4), ('reject','no_result',0),
                ('planned','planned',0), ('checked','no_result',0), ('checked','source_reviewed',1),
                ('old','candidate_found',0);
            INSERT INTO source_records VALUES
                ('a',1,3,20), ('b',2,10,21), ('c',1,2,20), ('d',1,5,20), ('e',3,1,22), ('f',3,2,22);
            INSERT INTO person_source_links VALUES
                ('lead','a'), ('lead','b'), ('reject','c'), ('planned','d'), ('checked','e'), ('old','f');
        """)

    def test_only_active_attempted_profiles_without_an_inspection_are_included(self):
        gaps = select_gaps(self.db)
        self.assertEqual(gaps["people_matching"], 2)
        self.assertEqual([p["person_id"] for p in gaps["people"]], ["reject", "lead"])
        self.assertEqual((gaps["people"][1]["attempts"], gaps["people"][1]["page"]), (1, 1))

    def test_page_filter_uses_a_linked_original_without_double_counting(self):
        self.assertEqual(select_gaps(self.db, page=2)["people"][0]["page"], 2)
        self.assertEqual(select_gaps(self.db, officers_only=True)["people_matching"], 1)

    def test_bounded_results_do_not_change_the_denominator_or_database(self):
        with closing(self.db.cursor()) as cursor:
            original_status = cursor.execute("SELECT research_status FROM person_entities WHERE person_id='reject'").fetchone()
        self.assertEqual(select_gaps(self.db, limit=0)["people"], [])
        self.assertEqual(select_gaps(self.db, limit=1)["people_matching"], 2)
        self.assertEqual(self.db.execute("SELECT research_status FROM person_entities WHERE person_id='reject'").fetchone(),
                         original_status)
        with self.assertRaises(ValueError):
            select_gaps(self.db, limit=501)
