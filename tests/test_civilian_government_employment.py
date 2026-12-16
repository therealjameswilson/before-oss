from contextlib import closing
from pathlib import Path
import sqlite3
import unittest

from oss_research.analytics import IDENTIFIED_EMPLOYER_SQL, identified_employer_affiliation

MIGRATION = Path(__file__).resolve().parents[1] / "migrations" / "012_reviewed_civilian_government_employment.sql"


class CivilianGovernmentEmploymentTests(unittest.TestCase):
    def database(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE affiliations(affiliation_id TEXT PRIMARY KEY,person_id,organization_id,relationship_type,
                 publication_status,claim_confidence,identity_confidence,pre_oss_temporal_basis,
                 employer_name_status,organization_name_as_found);
            CREATE TABLE claims(claim_id TEXT PRIMARY KEY,affiliation_id,person_id,claim_type,publication_status,claim_confidence);
            CREATE TABLE claim_sources(claim_id,source_id,support_type,PRIMARY KEY(claim_id,source_id));
            CREATE TABLE sources(source_id TEXT PRIMARY KEY,source_quality);
            INSERT INTO sources VALUES('s','A_direct_official');
            INSERT INTO affiliations VALUES('a','p','gov','government_assignment',
                 'published','high','confirmed','documented_prewar',NULL,'Government Agency');
            INSERT INTO affiliations VALUES('b','p','army','military_assignment',
                 'published','high','confirmed','explicit_immediate',NULL,'Army');
            INSERT INTO claims VALUES('c','a','p','other_pre_oss_affiliation','published','high');
            INSERT INTO claims VALUES('army','b','p','immediate_pre_oss_affiliation','published','high');
            INSERT INTO claim_sources VALUES ('c','s','supports'), ('army','s','supports');
        """)
        db.executescript(MIGRATION.read_text(encoding="utf-8"))
        return db

    def record(self,db,aid,cid):
        db.execute("INSERT INTO civilian_employment_reviews VALUES (?,?, 's','explicit_civilian_employment',"
                   "'Source names a civilian job.','test','2026-12-13T00:00:00Z')", (aid,cid))

    def matches(self,db):
        return [r[0] for r in db.execute(f"SELECT affiliation_id FROM affiliations a WHERE ({IDENTIFIED_EMPLOYER_SQL})")]

    def test_sql_and_public_predicate_only_count_reviewed_civilian_job(self):
        db = self.database()
        self.assertEqual(self.matches(db), [])
        self.assertFalse(identified_employer_affiliation({"relationship_type":"government_assignment","organization_id":"gov"}))
        self.record(db,"a","c")
        self.assertEqual(self.matches(db), ["a"])
        self.assertTrue(identified_employer_affiliation({"relationship_type":"government_assignment","organization_id":"gov",
                                                         "civilian_employment_source_id":"s"}))
        self.assertFalse(identified_employer_affiliation({"relationship_type":"military_assignment","organization_id":"army",
                                                          "civilian_employment_source_id":"s"}))

    def test_rejects_military_records_and_other_claims(self):
        db = self.database()
        with self.assertRaises(sqlite3.IntegrityError):
            self.record(db,"b","army")
        with self.assertRaises(sqlite3.IntegrityError):
            self.record(db,"a","army")
        db.execute("UPDATE claim_sources SET support_type='context_only' WHERE claim_id='c'")
        with self.assertRaises(sqlite3.IntegrityError):
            self.record(db,"a","c")

    def test_downgraded_claim_stops_counting_without_destroying_review(self):
        db = self.database()
        self.record(db,"a","c")
        db.execute("UPDATE claims SET claim_confidence='medium'")
        self.assertEqual(self.matches(db), [])
        self.assertEqual(db.execute("SELECT count(*) FROM civilian_employment_reviews").fetchone()[0], 1)
