from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1205_page144_closeout import CASES


class Page144CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-page144-closeout_batch-1205_2026-12-01.json"
        cls.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))

    def test_only_original_source_inspection_gaps_receive_new_attempts(self):
        attempts = {int(a.key.rsplit("-",1)[1]):a for a in self.bundle.research_attempts}
        self.assertEqual(attempts.keys(),CASES.keys() | {26,37})
        self.assertEqual(len(attempts),20)
        self.assertTrue(all(a.attempt_number==2 and a.outcome=="source_reviewed" for a in attempts.values()))
        self.assertEqual({c.person_id for c in self.bundle.claims},
                         {attempts[26].person_id,attempts[37].person_id})

    def test_explicit_leave_from_wesleyan_is_not_an_exact_end_date(self):
        ferraro,wesleyan,harvard = self.bundle.affiliations
        self.assertEqual((wesleyan.organization_name_as_found,wesleyan.pre_oss_temporal_basis),
                         ("Connecticut Wesleyan University","explicit_immediate"))
        self.assertTrue(wesleyan.immediate_pre_oss and wesleyan.last_civilian_pre_service)
        self.assertIsNone(wesleyan.end_date)
        self.assertFalse(harvard.immediate_pre_oss or harvard.last_civilian_pre_service)
        self.assertTrue(all(a.identity_confidence=="high_confidence" and a.claim_confidence=="high"
                            for a in (wesleyan,harvard)))
        self.assertEqual(ferraro.publication_status,"publish_qualified")
        self.assertEqual(ferraro.identity_confidence,"probable")
        self.assertFalse(ferraro.immediate_pre_oss or ferraro.last_civilian_pre_service)
        self.assertNotEqual(ferraro.person_id,wesleyan.person_id)
