from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from scripts.audit_reviewed_checkpoint import STABLE_TABLES, audit


class ReviewedCheckpointAuditTests(unittest.TestCase):
    def setUp(self):
        scratch=self.enterContext(tempfile.TemporaryDirectory())
        self.paths={k:Path(scratch)/f"{k}.sqlite" for k in ("baseline","candidate","replay","snapshot")}
        for kind,path in self.paths.items():
            with closing(sqlite3.connect(path)) as db:
                db.executescript("""
                CREATE TABLE source_records(source_record_id TEXT PRIMARY KEY, box_number INT,
                    raw_row_text TEXT, entity_resolution_status TEXT, entity_resolution_evidence TEXT);
                CREATE TABLE person_source_links(person_id TEXT, source_record_id TEXT UNIQUE);
                CREATE TABLE person_entities(person_id TEXT PRIMARY KEY, research_status TEXT, identity_status TEXT);
                CREATE TABLE research_attempts(attempt_id TEXT PRIMARY KEY, person_id TEXT, created_at TEXT);
                CREATE TABLE research_queue(person_id TEXT PRIMARY KEY, research_status TEXT, updated_at TEXT);
                CREATE TABLE affiliations(affiliation_id TEXT PRIMARY KEY, person_id TEXT NOT NULL, relation TEXT);
                CREATE TABLE claims(claim_id TEXT PRIMARY KEY, person_id TEXT NOT NULL, statement TEXT);
                CREATE TABLE claim_sources(claim_id TEXT, source_id TEXT, PRIMARY KEY(claim_id, source_id));
                INSERT INTO source_records VALUES('row-1',731,'Doe Example','unresolved','initial');
                INSERT INTO source_records VALUES('row-2',732,'Doe Other','unresolved','initial');
                INSERT INTO person_source_links VALUES('p-1','row-1');
                INSERT INTO person_source_links VALUES('p-2','row-2');
                INSERT INTO person_entities VALUES('p-1','requires_archival_review','unresolved');
                INSERT INTO person_entities VALUES('p-2','requires_archival_review','unresolved');
                INSERT INTO research_queue VALUES('p-1','requires_archival_review',NULL);
                INSERT INTO research_queue VALUES('p-2','requires_archival_review',NULL);
                INSERT INTO affiliations VALUES('aff-1','p-1','student');
                INSERT INTO affiliations VALUES('aff-2','p-2','student');
                INSERT INTO claims VALUES('c-1','p-1','study');
                INSERT INTO claims VALUES('c-2','p-2','study');
                INSERT INTO claim_sources VALUES('c-1','s-1');
                INSERT INTO claim_sources VALUES('c-2','s-1');
                """)
                for t in ("organizations","sources"):
                    db.execute(f"CREATE TABLE {t}(id TEXT PRIMARY KEY)")
                if kind!="baseline":
                    db.execute("INSERT INTO research_attempts VALUES('a-1','p-1',?)",(kind,))
                    db.execute("UPDATE source_records SET entity_resolution_evidence='further review' WHERE source_record_id='row-1'")
                    db.execute("UPDATE research_queue SET updated_at=? WHERE person_id='p-1'",(kind,))
                db.commit()

    def check(self):
        return audit(**self.paths,box=731,expected_attempts=1)

    def test_accepts_review_annotation_and_different_clock_fields(self):
        report=self.check()
        self.assertEqual(report["stable_tables_verified"],len(STABLE_TABLES))
        self.assertEqual(report["new_research_attempts"],1)
        self.assertEqual(report["identity_annotations_changed"]["entity_resolution_evidence"],{731:1})

    def test_rejects_changed_printed_row_even_if_replays_agree(self):
        for kind in ("candidate","replay","snapshot"):
            with closing(sqlite3.connect(self.paths[kind])) as db:
                db.execute("UPDATE source_records SET raw_row_text='Different spelling'")
                db.commit()
        with self.assertRaisesRegex(ValueError,"source_records differs between candidate and baseline"):
            self.check()

    def test_rejects_stale_snapshot(self):
        with closing(sqlite3.connect(self.paths["snapshot"])) as db:
            db.execute("DELETE FROM research_attempts WHERE attempt_id='a-1'")
            db.commit()
        with self.assertRaisesRegex(ValueError,"research_attempts differs between candidate and snapshot"):
            self.check()

    def test_rejects_queue_status_mismatch_in_snapshot(self):
        with closing(sqlite3.connect(self.paths["snapshot"])) as db:
            db.execute("UPDATE research_queue SET research_status='completed' WHERE person_id='p-1'")
            db.commit()
        with self.assertRaisesRegex(ValueError,"research_queue differs between candidate and snapshot"):
            self.check()

    def test_rejects_outside_person_change_even_if_replays_agree(self):
        for kind in ("candidate","replay","snapshot"):
            with closing(sqlite3.connect(self.paths[kind])) as db:
                db.execute("UPDATE person_entities SET research_status='completed' WHERE person_id='p-2'")
                db.commit()
        with self.assertRaisesRegex(ValueError,"person_entities differs between candidate and baseline outside"):
            self.check()

    def test_rejects_correct_attempt_count_assigned_to_wrong_box(self):
        for kind in ("candidate","replay","snapshot"):
            with closing(sqlite3.connect(self.paths[kind])) as db:
                db.execute("UPDATE research_attempts SET person_id='p-2'")
                db.commit()
        with self.assertRaisesRegex(ValueError,"research_attempts differs between candidate and baseline outside"):
            self.check()

    def test_rejects_outside_affiliation_claim_and_citation_changes(self):
        for table,sql in (
            ("affiliations","UPDATE affiliations SET relation='employment' WHERE person_id='p-2'"),
            ("claims","UPDATE claims SET statement='hired' WHERE person_id='p-2'"),
            ("claim_sources","UPDATE claim_sources SET source_id='s-2' WHERE claim_id='c-2'"),
        ):
            with self.subTest(table=table):
                for kind in ("candidate","replay","snapshot"):
                    with closing(sqlite3.connect(self.paths[kind])) as db:
                        db.execute(sql)
                        db.commit()
                with self.assertRaisesRegex(ValueError,f"{table} differs between candidate and baseline outside"):
                    self.check()
                for kind in ("candidate","replay","snapshot"):
                    with closing(sqlite3.connect(self.paths[kind])) as db:
                        db.execute(f"ATTACH DATABASE ? AS original",(str(self.paths["baseline"]),))
                        db.execute(f"DELETE FROM main.{table}")
                        db.execute(f"INSERT INTO main.{table} SELECT * FROM original.{table}")
                        db.commit()

    def test_accepts_in_box_citation_change(self):
        for kind in ("candidate","replay","snapshot"):
            with closing(sqlite3.connect(self.paths[kind])) as db:
                db.execute("UPDATE claim_sources SET source_id='s-2' WHERE claim_id='c-1'")
                db.commit()
        self.assertIn("claim_sources",self.check()["outside_cohort_tables_verified"])
