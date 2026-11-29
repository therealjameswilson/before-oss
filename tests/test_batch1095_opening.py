import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1095_page185_opening as batch


class Page185OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(batch.build_bundle())

    def test_reproducible_distinct_reviews_and_decisions(self):
        self.assertEqual(batch.build_bundle(), json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len({item.person_id for item in self.bundle.research_attempts}), 8)
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual({record[4] for record in batch.ARMY}, {row["target_id"] for row in csv.DictReader(stream)})

    def test_guiet_brothers_do_not_share_premilitary_affiliations(self):
        jean = [item for item in self.bundle.affiliations if item.person_id == batch.JEAN]
        self.assertEqual({item.relationship_type for item in jean}, {"student", "military_assignment"})
        self.assertEqual({item.role_title for item in jean if item.immediate_pre_oss}, {"soldier in training"})
        pierre, = [item for item in self.bundle.affiliations if item.person_id == batch.PIERRE]
        self.assertEqual(pierre.role_title, "actor")
        self.assertIsNone(pierre.organization_key)
        self.assertEqual(pierre.publication_status, "publish_qualified")

    def test_gurfein_last_civilian_is_distinct_from_immediacy(self):
        rows = [item for item in self.bundle.affiliations if item.person_id == batch.MURRAY]
        self.assertFalse(any(item.immediate_pre_oss for item in rows))
        self.assertEqual({item.organization_key for item in rows if item.last_civilian_pre_service}, {"nyda"})
        self.assertEqual({item.organization_key for item in rows if not item.last_civilian_pre_service}, {"nyda", "sdny"})
        self.assertTrue(all(item.relationship_type == "employment" for item in rows))
