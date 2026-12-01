from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1266_protocol_followup import officer_reference_mismatch


class ProtocolFollowupBatchTests(unittest.TestCase):
    def test_compare_reference_without_treating_prefix_or_padding_as_disagreement(self):
        header = "CONGRESSIONAL RECORD-SENATE"
        entry = "Lt. Col. Francis Byron Mills, O-012345,"
        body = f"{header}\n{entry}"
        self.assertFalse(officer_reference_mismatch(body, "12345"))
        self.assertFalse(officer_reference_mismatch(body, None))
        self.assertFalse(officer_reference_mismatch(entry, "12346"))
        self.assertFalse(officer_reference_mismatch(f"{body}\n{entry}", "12346"))
        self.assertTrue(officer_reference_mismatch(body, "12346"))

    def test_disputed_or_late_evidence_does_not_create_an_affiliation(self):
        path = Path(__file__).resolve().parents[1] / "research/evidence-protocol-followup_batch-1266_2026-12-01.json"
        bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        self.assertFalse(bundle.affiliations)
        self.assertEqual(len(bundle.research_attempts), 3)
        self.assertCountEqual(
            [u.research_status for u in bundle.person_updates],
            ["requires_archival_review", "conflicting_sources", "requires_archival_review"],
        )
        conflict, = bundle.claims
        self.assertEqual(conflict.claim_type, "identity")
        self.assertEqual(conflict.publication_status, "conflicting")
        self.assertTrue(any(s.support_type == "contradicts" for s in conflict.sources))
        self.assertIsNone(conflict.affiliation_key)
        self.assertTrue(any("January 1946" in (u.identity_evidence or "") for u in bundle.person_updates))


if __name__ == "__main__":
    unittest.main()
