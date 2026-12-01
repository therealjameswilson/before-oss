import sqlite3
import unittest

from oss_research.research_coverage import research_log_counts


class ResearchLogCoverageTests(unittest.TestCase):
    def test_attempts_and_inspections_are_distinct_and_active_only(self):
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        connection.executescript("""
            CREATE TABLE person_entities (person_id TEXT PRIMARY KEY);
            CREATE TABLE entity_supersessions (superseded_person_id TEXT);
            CREATE TABLE research_attempts (
                person_id TEXT, outcome TEXT, sources_reviewed INTEGER
            );
            INSERT INTO person_entities VALUES
                ('inspected'), ('discovery'), ('planned'), ('budget'),
                ('superseded'), ('untouched');
            INSERT INTO entity_supersessions VALUES ('superseded');
            INSERT INTO research_attempts VALUES
                ('inspected', 'candidate_found', 0),
                ('inspected', 'source_reviewed', 1),
                ('inspected', 'source_reviewed', 3),
                ('discovery', 'candidate_found', 0),
                ('planned', 'planned', 9),
                ('budget', 'skipped_budget', 9),
                ('superseded', 'source_reviewed', 3);
        """)
        self.assertEqual(research_log_counts(connection), (2, 1))
        connection.execute("DELETE FROM research_attempts")
        self.assertEqual(research_log_counts(connection), (0, 0))
