import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1159_page249_kilgour import LIBRARY, OUT, PERSON


class KilgourTests(unittest.TestCase):
    def test_library_job_is_not_an_enrollment_or_immediate_transfer(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        job, = bundle.affiliations
        claim, = bundle.claims
        self.assertEqual(PERSON,job.person_id)
        self.assertEqual(LIBRARY,bundle.organizations[0].organization_id)
        self.assertEqual(("1935","1942"),(job.start_date,job.end_date))
        self.assertEqual("employment",job.relationship_type)
        self.assertEqual("high",job.claim_confidence)
        self.assertTrue(job.last_civilian_pre_service)
        self.assertFalse(job.immediate_pre_oss)
        self.assertIn("at year precision",claim.temporal_assessment)
        self.assertEqual(5,len(claim.sources))
