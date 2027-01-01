import shutil
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.audit_catalog_file_locator_import import audit
from scripts.audit_oss_catalog_pointer_pilot import pair
from scripts.import_verified_catalog_file_locators import apply


class CatalogFileLocatorReviewTests(unittest.TestCase):
    def test_independent_comparison_keeps_box_conflicts_separate(self):
        row = {"parts":["Foo","Bar","G","Jr."],"serial":"SYN12345","box":850}
        record = {"title":"Foo, Bar G., Jr., Capt - [Serial Number] SYN12345",
                  "levelOfDescription":"fileUnit",
                  "ancestors":[{"naId":1593270,"distance":1,"levelOfDescription":"series"}],
                  "physicalOccurrences":[{"mediaOccurrences":[{"containerId":"Box 850"}]}]}
        self.assertEqual(pair(row,record),(True,"name_serial_box",False))
        self.assertEqual(pair(dict(row,box=851),record),(True,"name_serial_box_disagreement",False))
        self.assertFalse(pair(dict(row,serial="SYN67890"),record)[0])
        with self.assertRaises(ValueError):
            pair(row,dict(record,levelOfDescription="item"))

    def fixture(self, root, old_naid):
        before, after = root/"before.sqlite",root/"after.sqlite"
        with sqlite3.connect(before) as db:
            db.executescript("""
                CREATE TABLE source_records (source_record_id TEXT PRIMARY KEY, source_pdf_sha256 TEXT,
                    source_page INTEGER, source_row_number INTEGER, display_name TEXT, box_number INTEGER,
                    serial_number_normalized TEXT);
                CREATE TABLE person_entities (person_id TEXT PRIMARY KEY, nara_catalog_id TEXT,
                    personnel_file_indexed INTEGER, personnel_file_digitized INTEGER,
                    personnel_file_reviewed INTEGER, research_status TEXT);
                CREATE TABLE person_source_links (source_record_id TEXT, person_id TEXT);
                CREATE TABLE entity_supersessions (superseded_person_id TEXT);
                INSERT INTO source_records VALUES ('r1','index',512,8,'Example Person',850,'SYN12345');
                INSERT INTO person_source_links VALUES ('r1','p1');
            """)
            db.execute("INSERT INTO person_entities VALUES ('p1',?,1,0,0,'needs_identity_review')",(old_naid,))
        shutil.copyfile(before,after)
        path = Path(__file__).resolve().parents[1]/"migrations/011_archival_catalog_file_locator_reviews.sql"
        with sqlite3.connect(after) as db:
            db.executescript(path.read_text())
        return before,after

    def test_update_is_durable_idempotent_and_does_not_relabel_review(self):
        with TemporaryDirectory() as tmp:
            before,after = self.fixture(Path(tmp),"1263923")
            attr = dict(source_record_id="r1",person_id="p1",naid=1234567,object_key="metadata",object_sha256="a"*64)
            review = dict(inventory_sha256="b"*64,database_sha256="c"*64)
            with sqlite3.connect(after.as_uri()+"?mode=rw",uri=True) as db:
                changed = apply(db,before,review,[attr],"2026-12-12T12:00:00+00:00")
                self.assertEqual(changed,{"updated_file_locator":1,"replaced_generic_army_locator":1})
                self.assertEqual(apply(db,before,review,[attr],"2026-12-12T12:00:00+00:00"),{"already_reviewed":1})
                self.assertEqual(db.execute("SELECT personnel_file_digitized,personnel_file_reviewed,research_status FROM person_entities").fetchone(),
                                 (0,0,"needs_identity_review"))
            self.assertEqual(audit(before,after)["new_or_replaced_file_locators"],1)

    def test_existing_person_level_locator_is_preserved(self):
        with TemporaryDirectory() as tmp:
            before,after = self.fixture(Path(tmp),"9876543")
            attr = dict(source_record_id="r1",person_id="p1",naid=1234567,object_key="metadata",object_sha256="a"*64)
            review = dict(inventory_sha256="b"*64,database_sha256="c"*64)
            with sqlite3.connect(after.as_uri()+"?mode=rw",uri=True) as db:
                self.assertEqual(apply(db,before,review,[attr],"2026-12-12T12:00:00+00:00"),{"withheld_existing_locator":1})
                self.assertEqual(db.execute("SELECT nara_catalog_id FROM person_entities").fetchone(),("9876543",))
