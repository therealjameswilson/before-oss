import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import PERSON
from scripts.generate_batch1064_page154_bundle import ARMY, OUTPUT, ROWS, build_bundle


class Batch1064Page154Test(unittest.TestCase):
    def setUp(self):
        self.raw = build_bundle()
        self.bundle = EvidenceBundle.model_validate(self.raw)

    def test_saved_bundle_and_coverage(self):
        self.assertEqual(self.raw, json.loads(OUTPUT.read_bytes()))
        self.assertEqual(set(ROWS), set(range(1, 47)) - {16})
        ids = {a.person_id for a in self.bundle.research_attempts}
        self.assertEqual(len(ids), 45)
        self.assertEqual(ids, {u.person_id for u in self.bundle.person_updates})
        self.assertNotIn(PERSON, ids)

    def test_code_observations_are_not_employment(self):
        army = [a for a in self.bundle.affiliations if not a.organization_key]
        self.assertEqual(len(army), len(ARMY))
        self.assertEqual(sum(a.relationship_type == "student" for a in army), 3)
        for record in army:
            self.assertFalse(record.last_civilian_pre_service or record.immediate_pre_oss)
            self.assertEqual(record.claim_confidence, "medium")
            self.assertEqual(record.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertNotIn(ROWS[39][0], {a.person_id for a in army})

    def test_similar_entries_remain_separate_and_estelle_has_distinct_roles(self):
        affiliations = self.bundle.affiliations
        self.assertTrue(any(a.person_id == ROWS[7][0] and a.relationship_type == "military_assignment" for a in affiliations))
        self.assertFalse(any(a.person_id in {ROWS[11][0], ROWS[23][0]} for a in affiliations))
        estelle = [a for a in affiliations if a.person_id == ROWS[24][0]]
        self.assertEqual({(a.organization_key, a.relationship_type) for a in estelle},
                         {("fis", "government_assignment"), ("nlrb", "employment")})
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in estelle))
        self.assertEqual(len([c for c in self.bundle.claims if c.publication_status == "withheld_low_confidence"]), 3)
