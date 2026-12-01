"""Regression checks for the reviewed evidence in the page 269 checkpoint."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page269EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        evidence = (Path(__file__).resolve().parents[1] / "research" /
                    "evidence-page269-documentary_batch-1179_2026-11-30.json")
        cls.bundle = EvidenceBundle.model_validate_json(evidence.read_text(encoding="utf-8"))

    def test_three_first_reviews_for_distinct_profiles(self):
        self.assertEqual(len(self.bundle.research_attempts), 3)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 3)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_earlier_teaching_separate_from_editorship(self):
        jobs = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        editor, = [a for a in self.bundle.affiliations if a.relationship_type == "professional_affiliation"]
        self.assertSetEqual({a.organization_name_as_found for a in jobs}, {"AUB", "University of Miami"})
        self.assertTrue(all(a.person_id == editor.person_id and a.employer_name_status == "named" for a in jobs))
        self.assertIsNone(editor.employer_name_status)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in jobs + [editor]))

    def test_military_predecessor_is_not_employment(self):
        military, = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual(military.relationship_type, "military_assignment")
        self.assertEqual(military.pre_oss_temporal_basis, "strongly_date_bounded")
        self.assertIsNone(military.employer_name_status)
        self.assertFalse(military.last_civilian_pre_service)
        claim, = [c for c in self.bundle.claims if c.affiliation_key == military.key]
        self.assertTrue(any(s.source_key.endswith("-lebaigue-study") for s in claim.sources))

    def test_unverified_name_match_does_not_publish_education(self):
        candidate, = [p for p in self.bundle.person_updates if p.research_status == "needs_identity_review"]
        self.assertFalse(any(a.person_id == candidate.person_id for a in self.bundle.affiliations))
        self.assertFalse(any(c.person_id == candidate.person_id for c in self.bundle.claims))
        self.assertFalse(candidate.name_variants)
