import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1063_page153_bundle import ARMY, OUTPUT, ROWS, build_bundle


class Batch1063Page153Test(unittest.TestCase):
    def setUp(self):
        self.raw = build_bundle()
        self.bundle = EvidenceBundle.model_validate(self.raw)

    def test_checked_in_bundle_and_scope(self):
        self.assertEqual(json.loads(OUTPUT.read_text(encoding="utf-8")), self.raw)
        self.assertEqual(set(ROWS), set(range(1, 47)) - {16, 32, 36})
        self.assertEqual(len(self.bundle.research_attempts), 43)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 43)

    def test_army_observations_never_stand_for_employer_or_oss_sequence(self):
        occupations = [a for a in self.bundle.affiliations if a.occupation]
        self.assertEqual(len(occupations), len(ARMY))
        for result in occupations:
            self.assertIsNone(result.organization_key)
            self.assertFalse(result.immediate_pre_oss or result.last_civilian_pre_service)
            self.assertEqual(result.pre_oss_temporal_basis, "temporal_relation_uncertain")
            self.assertEqual(result.publication_status, "publish_qualified")

    def test_government_assignment_and_withheld_duplicate(self):
        immediate = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual(len(immediate), 1)
        self.assertEqual(immediate[0].person_id, ROWS[33][0])
        self.assertEqual(immediate[0].relationship_type, "government_assignment")
        self.assertFalse(immediate[0].last_civilian_pre_service)
        possible_duplicate = next(a for a in self.bundle.affiliations if a.person_id == ROWS[40][0])
        self.assertEqual(possible_duplicate.identity_confidence, "ambiguous")
        self.assertEqual(possible_duplicate.publication_status, "withheld_low_confidence")
        self.assertEqual(len([c for c in self.bundle.claims if c.publication_status == "withheld_low_confidence"]), 5)
