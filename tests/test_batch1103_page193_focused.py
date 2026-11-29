"""Policy checks for name and chronology dispositions on page 193."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1103_page193_focused import BENJI, OUTPUT, build


class Batch1103FocusedTest(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(build())

    def test_bundle_reproduces_reviewed_records(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(OUTPUT.read_text(encoding="utf-8")))
        people = {p.person_id for p in self.bundle.person_updates}
        self.assertEqual(len(people), 13)
        self.assertEqual(people, {a.person_id for a in self.bundle.research_attempts})
        self.assertTrue(all(p.manual_review_required and p.archival_review_priority == "high"
                            for p in self.bundle.person_updates))
        self.assertTrue(all(p.research_status != "no_reliable_result_after_protocol"
                            for p in self.bundle.person_updates))

    def test_benji_radio_occupation_is_not_a_published_employer(self):
        jobs = self.bundle.affiliations
        self.assertEqual(len(jobs), 1)
        job = jobs[0]
        self.assertEqual(job.person_id, BENJI)
        self.assertEqual(job.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertEqual(job.publication_status, "needs_review")
        self.assertFalse(job.immediate_pre_oss or job.last_civilian_pre_service)
        visible = [c for c in self.bundle.claims if c.publication_status in {"published", "publish_qualified"}]
        self.assertEqual([(c.person_id, c.claim_type, c.affiliation_key) for c in visible], [(BENJI, "occupation", None)])

    def test_no_unverified_names_merged_or_classified(self):
        self.assertTrue(all(p.personnel_category is None and p.commissioned_officer is None
                            for p in self.bundle.person_updates))
        self.assertTrue(all(p.identity_status not in {"confirmed", "high_confidence"}
                            for p in self.bundle.person_updates))
