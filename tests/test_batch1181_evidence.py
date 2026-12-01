"""Keep the published newspaper job separate from editorial and museum affiliations."""
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page271OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "research"
        path = root / "evidence-page271-documentary_batch-1181_2026-11-30.json"
        cls.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        cls.army = EvidenceBundle.model_validate_json(
            (root / "evidence-page271-army_batch-1181_2026-11-30.json").read_text(encoding="utf-8"))
        cls.closeout = EvidenceBundle.model_validate_json(
            (root / "evidence-page271-closeout_batch-1181_2026-11-30.json").read_text(encoding="utf-8"))
        with (root / "army_review_decisions_2026-11-30_batch1181_page271_army.csv").open(encoding="utf-8") as f:
            cls.decisions = list(csv.DictReader(f))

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

    def test_all_rows_have_individual_followups_not_duplicate_first_attempts(self):
        attempts = self.bundle.research_attempts + self.army.research_attempts + self.closeout.research_attempts
        self.assertEqual(len(attempts),46)
        self.assertEqual(len({a.person_id for a in attempts}),46)
        self.assertEqual(sorted(a.attempt_number for a in attempts),[2]*45+[3])

    def test_army_occupation_codes_do_not_cross_dossiers(self):
        self.assertEqual(len(self.army.affiliations),8)
        self.assertTrue(all(a.employer_name_status is None for a in self.army.affiliations))
        self.assertEqual(len(self.decisions),14)
        self.assertEqual(sum(d["decision"]=="rejected" for d in self.decisions),4)
        for row in (3,18,19,21,30,46):
            a, = [a for a in self.army.research_attempts if a.key.endswith(f"-attempt-{row}")]
            self.assertFalse(any(c.person_id==a.person_id for c in self.army.claims))
        shipped, = [a for a in self.army.research_attempts if a.key.endswith("-attempt-25")]
        other, = [a for a in self.closeout.research_attempts if a.key.endswith("-attempt-26")]
        self.assertNotEqual(shipped.person_id,other.person_id)
        self.assertFalse(any(c.person_id==other.person_id for c in self.closeout.claims))

    def test_a_directing_credit_does_not_create_verified_studio_employment(self):
        film, = self.closeout.affiliations
        self.assertEqual(film.relationship_type,"professional_affiliation")
        self.assertEqual(film.identity_confidence,"probable")
        self.assertEqual(film.publication_status,"publish_qualified")
        self.assertIsNone(film.employer_name_status)
        self.assertFalse(film.immediate_pre_oss)
        self.assertFalse(film.last_civilian_pre_service)
