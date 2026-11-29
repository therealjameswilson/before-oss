import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1092_page182_closing as closing
from scripts import generate_batch1092_page182_opening as opening


class Page182ClosingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = json.loads(closing.OUTPUT.read_bytes())
        if raw != closing.build_bundle():
            raise AssertionError("Closing Batch 1092 evidence must be reproducible")
        cls.bundle = EvidenceBundle.model_validate(raw)

    def test_first_attempts_and_distinct_repeat_filings(self):
        combined = [a for m in (opening, closing) for a in m.build_bundle()["research_attempts"]]
        self.assertEqual({int(a["key"].rsplit("-", 1)[1]) for a in combined}, set(range(1, 47)) - {7})
        self.assertEqual(len({a["person_id"] for a in combined}), 45)
        self.assertEqual({a["person_id"] for a in combined if a["attempt_number"] == 2}, {closing.MILTON})
        grimes = [p for p in self.bundle.person_updates if p.person_id in {
            "7d1fd082-cb2d-5b5f-b7b8-5947670016fb", "c53c188d-78aa-586e-988b-e69712309423",
        }]
        self.assertEqual(len(grimes), 2)
        self.assertTrue(all(p.identity_status == "ambiguous" and p.manual_review_required for p in grimes))

    def test_griffo_employer_is_neither_last_nor_military_predecessor(self):
        by_relationship = {a.relationship_type: a for a in self.bundle.affiliations if a.person_id == closing.FRANK}
        self.assertEqual(set(by_relationship), {"employment", "military_assignment"})
        employer = by_relationship["employment"]
        self.assertEqual(employer.claim_confidence, "confirmed")
        self.assertIsNone(employer.city)
        self.assertFalse(employer.last_civilian_pre_service or employer.immediate_pre_oss)
        self.assertTrue(by_relationship["military_assignment"].immediate_pre_oss)
        self.assertIsNone(by_relationship["military_assignment"].end_date)

    def test_only_concordant_wartime_occupation_is_published(self):
        milton, = [a for a in self.bundle.affiliations if a.person_id == closing.MILTON]
        self.assertIn("motorman", milton.role_title)
        self.assertIsNone(milton.organization_key)
        self.assertEqual(milton.publication_status, "publish_qualified")
        other_ids = {a[1] for a in closing.ARMY if a[1] != closing.MILTON}
        self.assertFalse(other_ids & {a.person_id for a in self.bundle.affiliations})
        self.assertEqual(next(p.research_status for p in self.bundle.person_updates if p.person_id == closing.ARVIE), "needs_temporal_review")
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = {r["target_id"]: r["decision"] for r in csv.DictReader(stream)}
        self.assertEqual(decisions, {a[4]: "conflicting" if a[1] == closing.ALBERT else "accepted" for a in closing.ARMY})

    def test_grimmel_identity_lead_remains_private(self):
        lead, = [c for c in self.bundle.claims if c.person_id == closing.GRIMMEL]
        self.assertEqual(lead.publication_status, "withheld_low_confidence")
        person = next(p for p in self.bundle.person_updates if p.person_id == closing.GRIMMEL)
        self.assertIsNone(person.name_variants)
        self.assertFalse(any(a.person_id == closing.GRIMMEL for a in self.bundle.affiliations))
