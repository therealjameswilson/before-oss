from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1267_rejection_followup import CASES, FIELDS, ROLLS


class RejectionFollowupTests(unittest.TestCase):
    def test_reopens_exact_scope_with_case_specific_reasons_without_employer_claims(self):
        path = Path(__file__).resolve().parents[1] / "research/evidence-rejection-followup_batch-1267_2026-12-01.json"
        bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        self.assertEqual({page: len(cases) for page, cases in CASES.items()}, {327: 7, 335: 15})
        self.assertEqual(len(bundle.person_updates), 22)
        self.assertEqual(len(bundle.research_attempts), 22)
        self.assertEqual(len({attempt.rejection_reasons for attempt in bundle.research_attempts}), 22)
        self.assertEqual({update.research_status for update in bundle.person_updates}, {"requires_archival_review"})
        self.assertTrue(all(not update.personnel_file_reviewed for update in bundle.person_updates))
        self.assertFalse(bundle.affiliations)
        self.assertFalse(bundle.claims)
        self.assertTrue(all(attempt.outcome == "source_reviewed" and attempt.sources_reviewed >= 3
                            for attempt in bundle.research_attempts))
        self.assertEqual(sum("field returned no hit" in attempt.research_notes
                             for attempt in bundle.research_attempts), len(FIELDS))
        self.assertEqual(sum("inclusion is not verified" in update.next_action
                             for update in bundle.person_updates), len(ROLLS))
        self.assertTrue(any("also AS" in attempt.rejection_reasons for attempt in bundle.research_attempts))
        self.assertTrue(any("Margeret with an e" in attempt.rejection_reasons for attempt in bundle.research_attempts))


if __name__ == "__main__":
    unittest.main()
