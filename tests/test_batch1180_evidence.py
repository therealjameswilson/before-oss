"""Ensure the first page 270 dossier preserves three separate roles."""
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page270OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "research"
        path = root / "evidence-page270-duncan-lee_batch-1180_2026-11-30.json"
        cls.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        cls.army = EvidenceBundle.model_validate_json(
            (root / "evidence-page270-army_batch-1180_2026-11-30.json").read_text(encoding="utf-8"))
        cls.close = EvidenceBundle.model_validate_json(
            (root / "evidence-page270-closeout_batch-1180_2026-11-30.json").read_text(encoding="utf-8"))
        with (root / "army_review_decisions_2026-11-30_batch1180_page270_army.csv").open(encoding="utf-8") as f:
            cls.decisions = list(csv.DictReader(f))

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

    def test_every_person_on_page_received_exactly_one_first_review(self):
        attempts = self.bundle.research_attempts + self.army.research_attempts + self.close.research_attempts
        self.assertEqual(len(attempts),46)
        self.assertEqual(len({a.person_id for a in attempts}),46)
        self.assertTrue(all(a.attempt_number==1 for a in attempts))

    def test_secondary_middles_and_common_names_do_not_transfer_occupations(self):
        self.assertEqual(len(self.decisions),16)
        self.assertEqual(sum(d["decision"]=="rejected" for d in self.decisions),1)
        for row in (3,16,22,24,29,30,35,37,38,39):
            a, = [a for a in self.army.research_attempts if a.key.endswith(f"-attempt-{row}")]
            self.assertFalse(any(c.person_id==a.person_id for c in self.army.claims))
        a, = [a for a in self.army.research_attempts if a.key.endswith("-attempt-37")]
        p, = [p for p in self.army.person_updates if p.person_id==a.person_id]
        self.assertEqual(p.research_status,"conflicting_sources")
        self.assertEqual(p.identity_status,"conflicting")
        self.assertEqual(len(self.army.affiliations),6)
        self.assertTrue(all(a.employer_name_status is None for a in self.army.affiliations))

    def test_new_jersey_guard_assignment_published_only_as_qualified(self):
        guard, = self.close.affiliations
        self.assertEqual(guard.relationship_type,"military_assignment")
        self.assertEqual(guard.claim_confidence,"medium")
        self.assertEqual(guard.identity_confidence,"probable")
        self.assertIsNone(guard.employer_name_status)
        self.assertFalse(guard.immediate_pre_oss)
        self.assertFalse(guard.last_civilian_pre_service)
        derek, = [p for p in self.close.person_updates if p.research_status=="needs_temporal_review"]
        self.assertFalse(any(c.person_id==derek.person_id for c in self.close.claims))
