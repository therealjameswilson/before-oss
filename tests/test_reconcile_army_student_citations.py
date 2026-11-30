import sqlite3
import unittest

from scripts.generate_batch1061_bundle import sources
from scripts.reconcile_army_student_citations import AMENDMENT, EARLIEST, LATER, correct_text, reconcile


class StudentCitationCorrectionTests(unittest.TestCase):
    def test_real_person_dates_are_not_coding_dates(self):
        text = "He attended Dartmouth before entering the Army in May 1943. The 1943 code 992 entry does not date admission."
        self.assertEqual(correct_text(text), text)

    def test_false_cutoff_is_not_replaced_by_an_automatic_enrollment(self):
        text = ("The November 1942 entry predates the verified May 1943 instruction for code 992. "
                "A wartime roster did not identify his school.")
        fixed = correct_text(text)
        self.assertIn("November 1942 entry records code 992", fixed)
        self.assertIn("does not independently establish enrollment", fixed)
        self.assertIn("A wartime roster did not identify his school.", fixed)
        self.assertNotIn("May 1943", fixed)
        self.assertEqual(correct_text(fixed), fixed)

    def test_reconciliation_updates_only_the_intended_claim_and_can_be_replayed(self):
        with sqlite3.connect(":memory:") as conn:
            conn.executescript("""
                CREATE TABLE person_entities (person_id TEXT PRIMARY KEY, identity_evidence TEXT, next_action TEXT);
                CREATE TABLE affiliations (affiliation_id TEXT PRIMARY KEY, relationship_type TEXT, research_notes TEXT);
                CREATE TABLE claims (claim_id TEXT PRIMARY KEY, affiliation_id TEXT, claim_text TEXT,
                    evidence_paraphrase TEXT, identity_match_assessment TEXT, temporal_assessment TEXT, match_notes TEXT);
                CREATE TABLE sources (source_id TEXT PRIMARY KEY, stable_url TEXT, archival_identifier TEXT, title TEXT, author_creator TEXT,
                    repository_publisher TEXT, publication_record_date TEXT, locator TEXT, access_date TEXT, source_quality TEXT,
                    collection_name TEXT, document_number TEXT, rights_notes TEXT, created_at TEXT);
                CREATE TABLE claim_sources (claim_id TEXT, source_id TEXT, support_type TEXT, locator_override TEXT,
                    PRIMARY KEY (claim_id, source_id));
                INSERT INTO person_entities VALUES ('p', 'Army entry in May 1943', 'Check named school');
                INSERT INTO affiliations VALUES ('a', 'student', 'The Army entry postdates the May 1943 instruction defining student code 992.');
                INSERT INTO claims VALUES ('c', 'a', 'An Army card records code 992.', NULL, 'Name match',
                    'The Army entry postdates the May 1943 instruction defining student code 992.', NULL);
                INSERT INTO claim_sources VALUES ('c', 'tech', 'supports', 'Physical p. 65, May 1943 instructions');
                INSERT INTO claim_sources VALUES ('c', 'other', 'context_only', 'Physical p. 65, May 1943 instructions');
            """)
            conn.execute("INSERT INTO sources (source_id, stable_url, locator) VALUES ('tech', ?, ?)",
                         (sources()[2]["stable_url"], "Physical p. 65; May 1943 student-code instruction"))
            conn.execute("INSERT INTO sources (source_id, stable_url) VALUES ('other', 'https://example.org/other')")
            first = reconcile(conn)
            self.assertEqual(first, dict(person_entities=0, affiliations=1, claims=1, source_locators=1, link_locators=1, new_citations=1))
            self.assertEqual(conn.execute("SELECT research_notes FROM affiliations").fetchone()[0], EARLIEST)
            self.assertEqual(conn.execute("SELECT locator_override FROM claim_sources WHERE source_id='tech'").fetchone()[0], LATER)
            self.assertEqual(conn.execute("SELECT locator_override FROM claim_sources WHERE source_id='other'").fetchone()[0],
                             "Physical p. 65, May 1943 instructions")
            self.assertEqual(conn.execute("SELECT support_type FROM claim_sources WHERE locator_override=?", (AMENDMENT,)).fetchone()[0],
                             "supports")
            self.assertFalse(any(reconcile(conn).values()))
