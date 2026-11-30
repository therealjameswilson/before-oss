"""Verify positive occupation evidence never promotes adjacent discovery leads."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1113_page203_opening as opening


class Page203OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_three_distinct_first_reviews_replay(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(3, len({r.person_id for r in self.bundle.research_attempts}))
        self.assertTrue(all(r.attempt_number == 1 for r in self.bundle.research_attempts))

    def test_michigan_is_earlier_employment_not_a_transfer(self):
        job, = self.bundle.affiliations
        self.assertEqual((opening.PAUL, "employment", "named", "1937", None),
                         (job.person_id, job.relationship_type, job.employer_name_status, job.start_date, job.end_date))
        self.assertFalse(job.immediate_pre_oss or job.last_civilian_pre_service)
        self.assertEqual("documented_prewar", job.pre_oss_temporal_basis)

    def test_museum_and_ship_leads_are_held(self):
        holds = [c for c in self.bundle.claims if c.person_id != opening.PAUL]
        self.assertEqual(2, len(holds))
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" and c.affiliation_key is None for c in holds))
