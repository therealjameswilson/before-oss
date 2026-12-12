"""Guard the distinction between a later identity match and pre-OSS work."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1573_wigner_temporal_correction import OUT


class WignerCorrectionTests(unittest.TestCase):
    def test_post_oss_card_is_not_prior_work(self):
        b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.assertEqual(len(b.person_updates),1)
        self.assertEqual(b.person_updates[0].identity_status,"confirmed")
        self.assertEqual(b.person_updates[0].research_status,"requires_archival_review")
        self.assertEqual(b.research_attempts[0].attempt_number,2)
        self.assertEqual(len(b.affiliations),1)
        a=b.affiliations[0]
        self.assertEqual(a.publication_status,"rejected")
        self.assertIsNone(a.end_date)
        self.assertEqual({c.claim_type:c.publication_status for c in b.claims},
                         {"identity":"published","occupation":"rejected"})
        self.assertTrue(all("October 3, 1946" in c.temporal_assessment for c in b.claims))


if __name__=="__main__":
    unittest.main()
