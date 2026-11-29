import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1094_page184_opening as batch


class Page184OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(batch.build_bundle())

    def test_reproducible_first_attempts_and_review_decisions(self):
        self.assertEqual(batch.build_bundle(), json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        attempts = self.bundle.research_attempts
        self.assertEqual(len({item.person_id for item in attempts}), 10)
        self.assertTrue(all(item.attempt_number == 1 and item.sources_reviewed >= 3 for item in attempts))
        self.assertEqual({item.person_id for item in attempts}, {item.person_id for item in self.bundle.person_updates})
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual({item[4] for item in batch.ARMY}, {item["target_id"] for item in decisions})
        self.assertEqual({item["decision"] for item in decisions}, {"accepted"})

    def test_distinguishes_immediate_military_and_earlier_study(self):
        affiliations = self.bundle.affiliations
        immediate, = [item for item in affiliations if item.immediate_pre_oss]
        self.assertEqual(immediate.person_id, batch.GRUNSETH)
        self.assertEqual(immediate.relationship_type, "military_assignment")
        self.assertEqual(immediate.pre_oss_temporal_basis, "explicit_immediate")
        student, = [item for item in affiliations if item.person_id == batch.GRUNSETH and item.relationship_type == "student"]
        self.assertEqual(student.end_date, "1942")
        self.assertFalse(student.last_civilian_pre_service)
        self.assertFalse(any(item.relationship_type in {"employment", "self_employment"} for item in affiliations))

    def test_limits_occupation_and_allied_claims(self):
        by_person = {item.person_id: item for item in self.bundle.affiliations if item.person_id != batch.GUBBINS}
        self.assertEqual(by_person[batch.GRUBER].occupation, "coal miner")
        self.assertIsNone(by_person[batch.GRUBER].organization_key)
        self.assertEqual(by_person[batch.GUATTARY].publication_status, "publish_qualified")
        allies = {batch.GUBBINS, batch.GUATTARY}
        self.assertFalse(any(item.immediate_pre_oss for item in self.bundle.affiliations if item.person_id in allies))
        for row, pid, *_ in batch.ARMY:
            with self.subTest(row=row):
                item = by_person[pid]
                self.assertIsNone(item.organization_key)
                self.assertEqual(item.publication_status, "publish_qualified")
                self.assertEqual(item.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertTrue(all(len(item.sources) >= 3 for item in self.bundle.claims))
