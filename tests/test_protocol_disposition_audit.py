import sqlite3
import unittest

from scripts.audit_protocol_dispositions import audit_dispositions


class ProtocolDispositionAuditTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE person_entities (
                person_id, commissioned_officer, difficulty_tier, archival_review_priority,
                personnel_file_reviewed, next_action, research_status
            );
            CREATE TABLE entity_supersessions (superseded_person_id);
            CREATE TABLE research_attempts (
                person_id, outcome, source_adapter, sources_reviewed, completed_at, rejection_reasons
            );
            CREATE TABLE person_source_links (person_id, source_record_id);
            CREATE TABLE source_records (source_record_id, source_page, source_row_number, box_number);
            INSERT INTO person_entities VALUES
                ('access',1,2,'high',0,'Find orders','no_reliable_result_after_protocol'),
                ('no-log',NULL,2,'unassessed',0,NULL,'no_reliable_result_after_protocol'),
                ('summarized',0,1,'low',1,'Signed chronology reviewed','no_reliable_result_after_protocol'),
                ('alias',1,1,'high',0,NULL,'no_reliable_result_after_protocol'),
                ('started',1,1,'high',0,NULL,'requires_archival_review');
            INSERT INTO entity_supersessions VALUES ('alias');
            INSERT INTO research_attempts VALUES
                ('access','error','cia',9,'now','Access denied'),
                ('access','skipped_budget','nara',5,'now','Not executed'),
                ('access','no_result','loc',0,'now',NULL),
                ('access','candidate_found','cia',0,NULL,NULL),
                ('summarized','source_reviewed','official_nara_cia_combined',2,'now','Different initial'),
                ('summarized','no_result','cia',0,'now',NULL),
                ('summarized','planned','nara',0,'now',NULL);
            INSERT INTO person_source_links VALUES
                ('access','first'), ('access','later'), ('summarized','second');
            INSERT INTO source_records VALUES ('first',40,10,52), ('later',12,6,16), ('second',82,18,129);
        """)

    def test_status_cohort_flags_and_bounds(self):
        summary = audit_dispositions(self.db, limit=2)
        self.assertEqual(summary["people_matching"], 3)
        indicators = summary["log_indicators_not_completion"]
        self.assertEqual(indicators["people_with_inspection"], 1)
        self.assertEqual(indicators["people_without_rejection_note"], 2)
        self.assertEqual(indicators["people_with_access_failure"], 1)
        self.assertEqual(indicators["people_with_cia_adapter_result"], 1)
        self.assertEqual(indicators["people_with_nara_adapter_result"], 0)
        self.assertEqual(indicators["people_with_loc_adapter_result"], 1)
        self.assertEqual(indicators["people_with_reviewed_original"], 1)
        self.assertEqual(indicators["people_with_archival_assessment"], 2)
        self.assertEqual(indicators["commissioned_indeterminate"], 1)
        by_id = {row["person_id"]: row for row in summary["people"]}
        self.assertEqual(set(by_id), {"access", "no-log"})
        self.assertEqual(by_id["access"]["source_page"], 12)
        self.assertEqual(by_id["access"]["box_number"], 16)
        self.assertIsNone(by_id["no-log"]["source_page"])

    def test_filter_never_discards_indeterminate_from_all_personnel(self):
        self.assertEqual(audit_dispositions(self.db, limit=0)["people"], [])
        self.assertEqual(audit_dispositions(self.db, commissioned=True)["people_matching"], 1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM research_attempts").fetchone()[0], 7)
        with self.assertRaises(ValueError):
            audit_dispositions(self.db, limit=501)

    def test_single_attempt_filter_is_read_only_and_ignores_planned_logs(self):
        self.db.execute("INSERT INTO research_attempts VALUES ('no-log','source_reviewed','manual',2,'now','Reviewed')")
        self.db.execute("INSERT INTO research_attempts VALUES ('no-log','planned','nara',0,'now',NULL)")
        summary = audit_dispositions(self.db, limit=1, single_attempt=True)
        self.assertEqual(summary["people_matching"],1)
        self.assertEqual(summary["people"][0]["person_id"],"no-log")
        self.assertEqual(summary["attempt_filter"],"one_nonplanned_log_record")
        self.assertEqual(summary["log_indicators_not_completion"]["commissioned_indeterminate"],1)
        self.assertEqual(audit_dispositions(self.db, commissioned=True, single_attempt=True)["people_matching"],0)
        self.assertEqual(self.db.execute("SELECT research_status FROM person_entities WHERE person_id='no-log'").fetchone()[0],
                         "no_reliable_result_after_protocol")


if __name__ == "__main__":
    unittest.main()
