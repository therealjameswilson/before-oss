"""Reproducibility and historical safeguards for closed first reviews."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1117_page207_army_careers as army
from scripts import generate_batch1117_page207_closing as closing
from scripts import generate_batch1117_page207_hoshide as opening


class Page207ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_all_forty_six_source_filings_have_distinct_attempts(self):
        self.assertEqual(EvidenceBundle.model_validate_json(closing.OUTPUT.read_text()), self.bundle)
        attempts = [*opening.build()["research_attempts"], *army.build()[0]["research_attempts"],
                    *(a.model_dump() for a in self.bundle.research_attempts)]
        self.assertEqual(46, len(attempts))
        self.assertEqual(46, len({a["person_id"] for a in attempts}))
        self.assertTrue(all(a["attempt_number"] == 1 and a["completed_at"] for a in attempts))

    def test_archival_pointer_and_name_hits_are_not_employment(self):
        self.assertEqual([], self.bundle.affiliations)
        claim, = self.bundle.claims
        self.assertEqual((closing.GENE, "identity", "publish_qualified"),
                         (claim.person_id, claim.claim_type, claim.publication_status))
        self.assertIn("Roll 7", claim.claim_text)
        self.assertIn("not been inspected", claim.identity_match_assessment)
        george, = (a for a in self.bundle.research_attempts if a.key.endswith("attempt-42"))
        self.assertEqual(71, george.candidate_sources_rejected)
        self.assertIn("Review Box 334", george.next_action)
