"""Guard the distinction between reviewed leads and publishable outcomes."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1103_page193_closing import OUTPUT, P, build


class Batch1103ClosingTest(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(build())

    def test_bundle_replays_fifteen_people_once_each(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 15)
        self.assertEqual(len(self.bundle.research_attempts), 15)

    def test_no_role_is_created_or_promoted(self):
        self.assertEqual(self.bundle.affiliations, [])
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" for c in self.bundle.claims))
        self.assertTrue(all(p.research_status in {"needs_identity_review", "requires_archival_review"}
                            and p.commissioned_officer is None and p.possible_duplicate_group is None
                            for p in self.bundle.person_updates))

    def test_hardin_casualty_is_a_different_given_name(self):
        record = next(a for a in self.bundle.research_attempts if a.key == P + "attempt-23")
        self.assertIn("James R. Hardin", record.rejection_reasons)
        self.assertEqual(record.candidate_sources_rejected, 1)

    def test_william_harding_leads_are_retained_with_separate_citations(self):
        record = next(c for c in self.bundle.claims if c.key == P + "review-30")
        self.assertEqual({s.source_key for s in record.sources},
                         {P + s for s in {"index", "ordnance", "norton", "rfc", "dartmouth"}})
