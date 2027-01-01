import sqlite3
import unittest

from scripts.stage_archival_requests import FIELDS, plan


class ArchivalRequestQueueTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE archival_catalog_file_locator_reviews(source_record_id,person_id,naid,series_naid);
        CREATE TABLE person_entities(person_id,nara_catalog_id,personnel_file_reviewed,research_status,archival_review_priority);
        CREATE TABLE source_records(source_record_id,archive_location,box_number,display_name,source_page,source_row_number);
        CREATE TABLE person_source_links(source_record_id,person_id);
        CREATE TABLE entity_supersessions(superseded_person_id);
        """)

    def add(self, i, box, *, priority="critical", current=None, reviewed=0, link=True, superseded=False):
        pid, sid, naid = f"person-{i}", f"filing-{i}", i + 10_000
        self.db.execute("INSERT INTO archival_catalog_file_locator_reviews VALUES (?,?,?,1593270)", (sid, pid, naid))
        self.db.execute("INSERT INTO person_entities VALUES (?,?,?,'requires_archival_review',?)",
                        (pid, str(naid if current is None else current), reviewed, priority))
        self.db.execute("INSERT INTO source_records VALUES (?,'record location',?,?,1,?)", (sid, box, f"Index name {i}", i))
        if link:
            self.db.execute("INSERT INTO person_source_links VALUES (?,?)", (sid, pid))
        if superseded:
            self.db.execute("INSERT INTO entity_supersessions VALUES (?)", (pid,))

    def test_requires_current_file_unit_and_live_source_link(self):
        self.add(1, 100)
        self.add(2, 100, current=555)
        self.add(3, 100, reviewed=1)
        self.add(4, 100, link=False)
        self.add(5, 100, superseded=True)
        rows, first = plan(self.db, 50)
        self.assertEqual(rows, first)
        self.assertEqual([r["person_id"] for r in rows], ["person-1"])
        self.assertEqual(tuple(rows[0]), FIELDS)
        self.assertEqual(rows[0]["catalog_description_url"], "https://catalog.archives.gov/id/10001")

    def test_first_batch_keeps_critical_box_groups_together(self):
        for i in (1, 2):
            self.add(i, 100)
        for i in (3, 4, 5):
            self.add(i, 200)
        self.add(6, 200, priority="high")
        rows, first = plan(self.db, 4)
        self.assertEqual(len(rows), 6)
        self.assertEqual([r["box"] for r in first], [200, 200, 200])
        _, larger = plan(self.db, 5)
        self.assertEqual([r["box"] for r in larger], [200, 200, 200, 100, 100])
