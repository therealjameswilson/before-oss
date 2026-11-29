"""Preserve Heckscher's distinct civilian and government roles."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1111_page201_opening as opening


class Page201OpeningTests(unittest.TestCase):
    def test_yale_named_employer_and_coi_separate_historical_assignment(self):
        bundle = EvidenceBundle.model_validate(opening.build())
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        job, government = bundle.affiliations
        self.assertEqual((job.organization_name_as_found, job.start_date, job.end_date, job.employer_name_status),
                         ("Yale University", "1939", "1941", "named"))
        self.assertEqual("government_assignment", government.relationship_type)
        self.assertIsNone(government.employer_name_status)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertIn("1942-03-11", next(s.locator for s in bundle.sources if s.key.endswith("loidl")))
        self.assertEqual({a.person_id for a in bundle.research_attempts}, {opening.PERSON})
