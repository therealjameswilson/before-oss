"""Check the first page 272 dossier separates employment and wartime affiliation."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page272OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = (Path(__file__).resolve().parents[1] / "research" /
                "evidence-page272-lemberger_batch-1182_2026-11-30.json")
        cls.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))

    def test_mining_and_legal_work_do_not_invent_an_employer(self):
        jobs = [a for a in self.bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual({j.role_title for j in jobs},{"Coal miner","Legal trainee"})
        self.assertTrue(all(j.employer_name_status=="unnamed" and j.organization_key is None for j in jobs))
        miner, = [j for j in jobs if j.role_title=="Coal miner"]
        self.assertEqual((miner.start_date,miner.city,miner.claim_confidence),("1941","Carmaux","high"))
        self.assertTrue(all(not j.last_civilian_pre_service and not j.immediate_pre_oss for j in jobs))

    def test_wartime_affiliations_preserve_timing_and_distinct_relationships(self):
        legion, = [a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"]
        resistance, = [a for a in self.bundle.affiliations if a.relationship_type=="professional_affiliation"]
        self.assertEqual(legion.publication_status,"publish_qualified")
        self.assertEqual(resistance.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertFalse(legion.immediate_pre_oss)
        self.assertFalse(resistance.immediate_pre_oss)
        attempt, = self.bundle.research_attempts
        self.assertEqual(attempt.attempt_number,1)
