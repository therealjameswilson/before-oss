import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1100_page190_opening as batch


class Page190OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_bundle_preserves_checked_person_ids_and_decisions(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(
            {int(attempt.key.rsplit("-", 1)[-1]): attempt.person_id for attempt in self.bundle.research_attempts},
            batch.COHORT,
        )
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(
                cls_rows := [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)],
                self.decisions,
            )
        self.assertEqual(len(cls_rows), 1)

    def test_contractor_banking_and_interagency_roles_are_distinct(self):
        jobs = {a.person_id: a.organization_name_as_found for a in self.bundle.affiliations if a.relationship_type == "employment"}
        self.assertEqual(jobs, {batch.HAMADA: "Contractors P.N.A.B.", batch.HAMBRO: "Bank of England"})
        self.assertEqual([(a.person_id, a.relationship_type) for a in self.bundle.affiliations if a.immediate_pre_oss],
                         [(batch.HAMADA, "military_assignment")])
        self.assertFalse(any(a.last_civilian_pre_service for a in self.bundle.affiliations))
        soe, = [a for a in self.bundle.affiliations if a.relationship_type == "government_assignment"]
        self.assertEqual(soe.organization_name_as_found, "Special Operations Executive")
        self.assertEqual(soe.publication_status, "publish_qualified")
