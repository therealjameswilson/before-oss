"""Check the two researched jobs and the separate name-only and vocation leads."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1114_page204_opening as opening


class Page204OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_durable_export_contains_five_first_reviews(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(5, len({a.person_id for a in self.bundle.research_attempts}))
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_two_named_employers_are_earlier_not_immediate(self):
        jobs = {a.person_id: a for a in self.bundle.affiliations if a.employer_name_status == "named"}
        self.assertEqual({opening.HENQUET, opening.HEPPNER}, jobs.keys())
        for job in jobs.values():
            self.assertEqual(("employment", "documented_prewar", "high", "published"),
                             (job.relationship_type, job.pre_oss_temporal_basis, job.claim_confidence, job.publication_status))
            self.assertFalse(job.immediate_pre_oss or job.last_civilian_pre_service)
            self.assertIsNone(job.start_date)
            self.assertIsNone(job.city)
        self.assertEqual("4c180026-8a07-5d3a-807e-b7cd548ef418",
                         next(o.organization_id for o in self.bundle.organizations if o.sector == "law"))

    def test_occupation_and_mission_leads_are_not_promoted(self):
        other, = [a for a in self.bundle.affiliations if a.person_id == opening.HENRIOTT]
        self.assertIsNone(other.organization_key)
        self.assertEqual("publish_qualified", other.publication_status)
        mission, = [c for c in self.bundle.claims if c.person_id == opening.HENRIKSEN]
        self.assertEqual("withheld_low_confidence", mission.publication_status)
        self.assertIsNone(mission.affiliation_key)
