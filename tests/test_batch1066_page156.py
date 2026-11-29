import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1066_opening_bundle import PERSON
from scripts.generate_batch1066_page156_bundle import ARMY, OUTPUT, ROWS, build_bundle


class Batch1066Page156Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def records(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == ROWS[row][0]]

    def test_attempt_roster_excludes_friis_checkpoint(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {37})
        ids = {a.person_id for a in self.bundle.research_attempts}
        self.assertEqual(len(ids), 45)
        self.assertEqual(ids, {u.person_id for u in self.bundle.person_updates})
        self.assertNotIn(PERSON, ids)

    def test_freund_rows_are_distinct_and_louis_code_is_withheld(self):
        self.assertNotEqual(ROWS[13][0], ROWS[14][0])
        rows = [u for u in self.bundle.person_updates if u.person_id in {ROWS[13][0], ROWS[14][0]}]
        self.assertEqual(len({u.possible_duplicate_group for u in rows}), 1)
        self.assertTrue(all(u.manual_review_required for u in rows))
        self.assertFalse(self.records(12) or self.records(13))
        self.assertEqual(self.records(14)[0].role_title, "actor or actress")
        for row in ARMY:
            (observation,) = self.records(row)
            self.assertIsNone(observation.organization_key)
            self.assertEqual(observation.publication_status, "publish_qualified")
            self.assertFalse(observation.immediate_pre_oss or observation.last_civilian_pre_service)

    def test_civilian_jobs_and_army_service_are_not_conflated(self):
        french = {a.organization_key: a for a in self.records(5)}
        self.assertTrue(french["usvi"].last_civilian_pre_service)
        self.assertEqual(french["usvi"].relationship_type, "employment")
        self.assertTrue(french["army-service"].immediate_pre_oss)
        self.assertEqual(french["army-service"].relationship_type, "military_assignment")
        frizzell = {a.organization_key: a for a in self.records(45)}
        self.assertEqual(frizzell["meacham"].relationship_type, "employment")
        self.assertFalse(frizzell["meacham"].last_civilian_pre_service)
        self.assertTrue(frizzell["army-service"].immediate_pre_oss)

    def test_student_and_chaplain_are_not_civilian_jobs(self):
        (froberg,) = self.records(46)
        self.assertEqual(froberg.relationship_type, "student")
        self.assertEqual(froberg.organization_key, "aam")
        avg = next(a for a in self.records(38) if a.organization_key == "avg")
        self.assertEqual(avg.relationship_type, "military_assignment")
        self.assertFalse(avg.immediate_pre_oss)
        for row in (10, 33):
            self.assertEqual(self.records(row)[0].relationship_type, "student")
