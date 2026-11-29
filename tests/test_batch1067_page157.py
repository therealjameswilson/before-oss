import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1067_opening_bundle import FRYE, FUCHS
from scripts.generate_batch1067_page157_bundle import ARMY, OUTPUT, ROWS, build_bundle


class Batch1067Page157Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def records(self, row):
        return [item for item in self.bundle.affiliations if item.person_id == ROWS[row][0]]

    def test_exact_attempt_roster_leaves_opening_checkpoint_intact(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {28, 36})
        ids = {a.person_id for a in self.bundle.research_attempts}
        self.assertEqual(len(ids), 44)
        self.assertEqual(ids, {u.person_id for u in self.bundle.person_updates})
        self.assertFalse({FRYE, FUCHS} & ids)

    def test_army_observations_and_skipped_codes_do_not_become_employers(self):
        for row in ARMY:
            (result,) = self.records(row)
            self.assertIsNone(result.organization_key)
            self.assertEqual(result.publication_status, "publish_qualified")
            self.assertFalse(result.immediate_pre_oss or result.last_civilian_pre_service)
        for row in (18, 19, 31, 34):
            self.assertEqual(self.records(row), [])
        self.assertEqual(self.records(14)[0].relationship_type, "student")

    def test_frodesen_student_and_military_roles_remain_distinct(self):
        uw, wac = self.records(1)
        self.assertEqual(uw.relationship_type, "student")
        self.assertEqual(wac.relationship_type, "military_assignment")
        self.assertEqual(wac.pre_oss_temporal_basis, "probable_immediate")
        self.assertEqual(wac.publication_status, "publish_qualified")
        self.assertFalse(uw.last_civilian_pre_service or wac.immediate_pre_oss)

    def test_fuehrer_individual_reviews_remain_separate(self):
        self.assertNotEqual(ROWS[40][0], ROWS[41][0])
        decisions = [u for u in self.bundle.person_updates if u.person_id in {ROWS[40][0], ROWS[41][0]}]
        self.assertEqual(len(decisions), 2)
        self.assertTrue(all(u.manual_review_required for u in decisions))
        self.assertFalse(self.records(40) or self.records(41))
