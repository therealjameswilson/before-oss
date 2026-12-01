"""Keep the published newspaper job separate from editorial and museum affiliations."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page271OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = (Path(__file__).resolve().parents[1] / "research" /
                "evidence-page271-documentary_batch-1181_2026-11-30.json")
        cls.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))

    def test_leichters_earlier_newspaper_is_the_only_named_employer(self):
        job, = [a for a in self.bundle.affiliations if a.employer_name_status=="named"]
        self.assertEqual(job.organization_name_as_found,"Arbeiter-Zeitung")
        self.assertEqual((job.start_date,job.end_date),("1925","1934"))
        self.assertEqual(job.relationship_type,"employment")
        self.assertFalse(job.immediate_pre_oss)
        self.assertFalse(job.last_civilian_pre_service)
        editorial = [a for a in self.bundle.affiliations if a.person_id==job.person_id and a.key!=job.key]
        self.assertEqual(len(editorial),2)
        self.assertTrue(all(a.relationship_type=="professional_affiliation" for a in editorial))

    def test_indochina_is_not_a_recreated_abyssinia_claim_or_named_job(self):
        expedition, = [a for a in self.bundle.affiliations
                       if a.organization_name_as_found=="American Museum of Natural History"]
        self.assertEqual(expedition.relationship_type,"professional_affiliation")
        self.assertEqual((expedition.start_date,expedition.end_date),("1931-10","1932-03"))
        self.assertIsNone(expedition.employer_name_status)
        self.assertFalse(expedition.immediate_pre_oss)
        self.assertEqual(sorted(a.attempt_number for a in self.bundle.research_attempts),[2,3])
