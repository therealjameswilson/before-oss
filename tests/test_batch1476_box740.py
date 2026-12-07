import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1476_box740_closeout import OUT, P, ROWS


class Box740ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.attempts = {a.key: a for a in bundle.research_attempts}
        cls.updates = {u.person_id: u for u in bundle.person_updates}

    def test_29_filings_without_box752_row_or_duplicate_merge(self):
        self.assertEqual(set(ROWS), {2, 3, 4, 5, 6, *range(8, 32)})
        self.assertEqual(len({a.person_id for a in self.attempts.values()}), 29)
        for pair in ((2,3), (9,10), (17,18)):
            self.assertNotEqual(*(self.attempts[P+f"attempt-{row}"].person_id for row in pair))
        candidate = self.attempts[P + "attempt-4"].person_id
        self.assertNotIn(candidate, {a.person_id for a in self.aff.values()})
        self.assertIn("May 1942", self.updates[candidate].identity_evidence)

    def test_later_card_and_code_do_not_backdate_study_or_work(self):
        for key in ("john-g-stary-row8-occupation-b909", "john-stavrou-civil-engineer-b910"):
            record = self.aff[key]
            self.assertEqual(record.publication_status, "rejected")
            self.assertEqual(record.relationship_type, "unknown")
            self.assertIsNone(record.end_date)
        self.assertEqual(self.aff[P + "8-1"].relationship_type, "military_assignment")
        self.assertNotIn(P + "29-1", self.aff)

    def test_board_evidence_keeps_three_distinct_parts_of_service_and_work(self):
        employment = self.aff["lewis-stavanja-white-motor-b910"]
        self.assertEqual(employment.organization_name_as_found, "White Motor Car Company")
        self.assertIsNone(employment.end_date)
        self.assertFalse(employment.last_civilian_pre_service or employment.immediate_pre_oss)
        self.assertTrue(self.aff["lewis-stavanja-army-b910"].immediate_pre_oss)
        self.assertIn("Officer Candidate School", self.aff[P + "24-1"].role_title)
        self.assertFalse(self.aff[P + "24-1"].immediate_pre_oss)

    def test_smith_candidate_qualified_and_departure_date_unproven(self):
        smith = self.aff["stavriancos-smith-b910"]
        self.assertEqual(smith.claim_confidence, "medium")
        self.assertEqual(smith.identity_confidence, "probable")
        self.assertIsNone(smith.end_date)
        self.assertFalse(smith.last_civilian_pre_service)
        self.assertIn(P + "ahr", {s.source_key for s in self.claim["employer-stavriancos-smith-b910"].sources})
