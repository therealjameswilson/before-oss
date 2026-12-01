"""Ensure the first page 270 dossier preserves three separate roles."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page270OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = (Path(__file__).resolve().parents[1] / "research" /
                "evidence-page270-duncan-lee_batch-1180_2026-11-30.json")
        cls.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))

    def test_period_firm_is_last_documented_civilian_employer(self):
        job, = [a for a in self.bundle.affiliations if a.last_civilian_pre_service]
        self.assertEqual(job.organization_name_as_found,"Donovan, Leisure, Newton, and Lumbard")
        self.assertEqual(job.employer_name_status,"named")
        self.assertEqual(job.start_date,"1939-09")
        self.assertEqual(job.end_date,"1942-07-01")
        self.assertEqual(job.claim_confidence,"confirmed")
        claim, = [c for c in self.bundle.claims if c.affiliation_key==job.key]
        self.assertTrue(any(s.source_key.endswith("-fbi-personnel") for s in claim.sources))

    def test_relief_affiliation_and_possible_government_predecessor_are_not_employers(self):
        rwr, = [a for a in self.bundle.affiliations if a.relationship_type=="professional_affiliation"]
        coi, = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertIsNone(rwr.employer_name_status)
        self.assertIsNone(coi.employer_name_status)
        self.assertEqual(coi.relationship_type,"government_assignment")
        self.assertEqual(coi.pre_oss_temporal_basis,"probable_immediate")
        self.assertEqual(coi.publication_status,"publish_qualified")
