"""Keep the 1941 predecessor appointment separate from civilian and Allied roles."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page276OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        evidence = (Path(__file__).resolve().parents[1] /
                    "research/evidence-page276-opening_batch-1186_2026-12-01.json")
        cls.bundle = EvidenceBundle.model_validate_json(evidence.read_text(encoding="utf-8"))

    def test_earlier_coi_government_service_does_not_create_a_named_employer(self):
        immediate, = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual(immediate.relationship_type, "government_assignment")
        self.assertEqual(immediate.pre_oss_temporal_basis, "strongly_date_bounded")
        self.assertEqual((immediate.start_date, immediate.end_date), ("1941-10", "1942-06"))
        self.assertTrue(all(a.employer_name_status is None for a in self.bundle.affiliations))

    def test_french_commands_and_education_have_no_asserted_oss_transition(self):
        commands = [a for a in self.bundle.affiliations if a.relationship_type == "military_assignment"]
        self.assertEqual(len(commands), 3)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in commands))
        self.assertEqual(len([a for a in self.bundle.affiliations if a.relationship_type == "student"]), 2)
