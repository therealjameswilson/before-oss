from pathlib import Path
import csv
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class SaraMorrisFollowupTests(unittest.TestCase):
    def test_printed_prefix_comparison_yields_only_a_qualified_occupation(self):
        bundle = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page330-sara-morris_batch-1202_2026-12-01.json").read_text(encoding="utf-8")
        )
        affinity, = bundle.affiliations
        claim, = bundle.claims
        attempt, = bundle.research_attempts
        self.assertEqual((attempt.attempt_number, attempt.sources_reviewed), (3, 4))
        self.assertEqual((claim.claim_type, claim.claim_confidence, claim.publication_status),
                         ("occupation", "medium", "publish_qualified"))
        self.assertTrue(any(s.key.endswith("-code") and "1-37" in s.locator for s in bundle.sources))
        self.assertEqual(affinity.relationship_type, "unknown")
        self.assertEqual(affinity.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertIsNone(affinity.organization_key)
        self.assertFalse(affinity.immediate_pre_oss or affinity.last_civilian_pre_service)
        self.assertEqual(bundle.person_updates[0].research_status, "occupation_only_found")
        self.assertEqual(bundle.person_updates[0].archival_review_priority, "high")
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1202_sara_morris.csv").open(
            encoding="utf-8", newline=""
        ) as src:
            decision, = csv.DictReader(src)
        self.assertEqual(decision["decision"], "accepted")
