"""Protect Lunning's earlier civilian chronology and the underlying evidence limits."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page285DocumentaryTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "research/evidence-page285-documentary_batch-1195_2026-12-01.json"
        self.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))

    def test_last_civilian_employer_is_separate_from_education_and_oss(self):
        self.assertEqual(len(self.bundle.affiliations), 4)
        jobs = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertEqual({a.organization_name_as_found for a in jobs}, {"New York State Labor Dept.", "Georg Jensen Inc., New York"})
        last, = [a for a in jobs if a.last_civilian_pre_service]
        self.assertEqual(last.organization_name_as_found, "Georg Jensen Inc., New York")
        self.assertFalse(any(a.immediate_pre_oss for a in self.bundle.affiliations))
        schools = [a for a in self.bundle.affiliations if a.relationship_type == "student"]
        self.assertEqual({a.organization_name_as_found for a in schools}, {"Harvard College", "Harvard Law School"})
        self.assertTrue(all(a.employer_name_status is None for a in schools))

    def test_unchecked_ocr_and_impossible_agency_date_are_not_asserted(self):
        attempt, = self.bundle.research_attempts
        self.assertIn("anachronistic", attempt.rejection_reasons)
        self.assertIn("was out of OSS", attempt.rejection_reasons)
        for claim in self.bundle.claims:
            supporting, = [s for s in claim.sources if s.support_type == "supports"]
            self.assertTrue(supporting.source_key.endswith("-school"))
        jobs = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertTrue(all(a.end_date is None for a in jobs))
