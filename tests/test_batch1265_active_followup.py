from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class ActiveFollowupBundleTest(unittest.TestCase):
    def test_only_student_claims_change_and_review_dispositions_stay_open(self):
        path = Path(__file__).resolve().parents[1] / "research/evidence-active-followup_batch-1265_2026-12-01.json"
        bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        self.assertEqual(len(bundle.person_updates), 3)
        self.assertCountEqual(
            [update.research_status for update in bundle.person_updates],
            ["requires_archival_review", "requires_archival_review", "needs_temporal_review"],
        )
        self.assertEqual(len(bundle.research_attempts), 3)
        self.assertTrue(all(attempt.outcome == "source_reviewed" and attempt.sources_reviewed >= 3
                            for attempt in bundle.research_attempts))
        self.assertEqual(len(bundle.affiliations), 3)
        for affiliation in bundle.affiliations:
            self.assertEqual(affiliation.relationship_type, "student")
            self.assertFalse(affiliation.immediate_pre_oss)
            self.assertFalse(affiliation.last_civilian_pre_service)
        by_org = {affiliation.organization_name_as_found: affiliation for affiliation in bundle.affiliations}
        colorado = by_org["Colorado State College of Education"]
        self.assertIsNone(colorado.end_date)
        self.assertIn("1936 or 1939", colorado.date_precision)
        clark = by_org["Clark University"]
        self.assertEqual(clark.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertEqual(clark.publication_status, "publish_qualified")
        self.assertEqual(by_org["Duke"].end_date, "1940")
        self.assertTrue(all(len(claim.sources) >= 2 for claim in bundle.claims))


if __name__ == "__main__":
    unittest.main()
