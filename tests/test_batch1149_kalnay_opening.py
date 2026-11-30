import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1149_kalnay_opening as kalnay


class KalnayOpeningTests(unittest.TestCase):
    def test_historical_affiliations_are_kept_separate(self):
        bundle = EvidenceBundle.model_validate(kalnay.build())
        rows = {a.key.removeprefix(kalnay.P): a for a in bundle.affiliations}
        self.assertEqual(rows["flis"].employer_name_status, "named")
        self.assertEqual(rows["flis"].pre_oss_temporal_basis, "probable_immediate")
        self.assertEqual(rows["radio"].claim_confidence, "medium")
        self.assertEqual(rows["gallery"].employer_name_status, "unnamed")
        self.assertEqual(rows["handbook"].relationship_type, "professional_affiliation")
        self.assertEqual(rows["maritime-study"].relationship_type, "student")
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in rows.values()))
        self.assertEqual(len(bundle.research_attempts), 1)


if __name__ == "__main__":
    unittest.main()
