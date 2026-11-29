import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1096_page186_opening as batch


class Page186OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(batch.build_bundle())

    def test_reproducible_six_distinct_filings_and_three_decisions(self):
        self.assertEqual(batch.build_bundle(), json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len({item.person_id for item in self.bundle.research_attempts}), 6)
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual({item[4] for item in batch.ARMY}, {row["target_id"] for row in csv.DictReader(stream)})

    def test_french_military_and_resistance_affiliation_are_not_civilian_employment(self):
        items = self.bundle.affiliations
        self.assertFalse(any(item.immediate_pre_oss or item.last_civilian_pre_service for item in items))
        self.assertFalse(any(item.relationship_type == "employment" for item in items))
        military, = [item for item in items if item.person_id == batch.GUYOMARD]
        self.assertEqual(military.relationship_type, "military_assignment")
        self.assertEqual(military.country, "Morocco")
        guyot = [item for item in items if item.person_id == batch.GUYOT]
        self.assertEqual({item.organization_name_as_found for item in guyot}, {"Confrérie Notre-Dame", "Phratrie"})
        self.assertEqual({item.relationship_type for item in guyot}, {"professional_affiliation"})

    def test_guthrie_same_name_is_withheld(self):
        self.assertFalse(any(item.person_id == batch.GUTHRIE for item in self.bundle.affiliations))
        lead, = [item for item in self.bundle.claims if item.person_id == batch.GUTHRIE]
        self.assertEqual(lead.publication_status, "withheld_low_confidence")
