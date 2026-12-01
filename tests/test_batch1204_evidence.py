from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class FernaldEvidenceTests(unittest.TestCase):
    def test_distinguishes_two_dated_directory_entries_from_last_or_immediate_role(self):
        path = Path(__file__).resolve().parents[1] / "research/evidence-page144-fernald_batch-1204_2026-12-01.json"
        data = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        employment, association = data.affiliations
        self.assertEqual((employment.relationship_type, employment.employer_name_status),
                         ("employment","named"))
        self.assertEqual((employment.organization_name_as_found, employment.city),("Smith Barney Co","Boston"))
        self.assertIn("1941",employment.date_precision)
        self.assertEqual((association.relationship_type, association.employer_name_status),
                         ("professional_affiliation",None))
        self.assertIn("1924",association.date_precision)
        self.assertTrue(all(a.claim_confidence == "high" and not (a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in data.affiliations))
        self.assertTrue(all(c.sources[0].support_type == "supports" and c.sources[1].support_type == "context_only"
                            for c in data.claims))
        self.assertEqual(data.research_attempts[0].attempt_number,2)
