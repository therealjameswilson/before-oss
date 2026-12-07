import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1478_box742_closeout import OUT, P, ROWS


class Box742ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.attempts = {a.key: a for a in bundle.research_attempts}
        cls.updates = {u.person_id: u for u in bundle.person_updates}

    def test_28_distinct_filings_and_no_steichen_claim_transfer(self):
        self.assertEqual(set(ROWS), {15, *range(18,24), *range(25,46)})
        self.assertEqual(len({a.person_id for a in self.attempts.values()}), 28)
        first = self.attempts[P+"attempt-18"].person_id
        second = self.attempts[P+"attempt-19"].person_id
        self.assertNotEqual(first, second)
        self.assertEqual(self.updates[first].identity_status, "high_confidence")
        self.assertEqual(self.updates[second].identity_status, "unresolved")
        self.assertNotIn(second, {a.person_id for a in self.aff.values()})
        self.assertIn("one character", self.updates[first].identity_evidence)

    def test_steinberg_publishing_and_government_work_separate_from_navy(self):
        owi = self.aff[P+"41-1"]
        self.assertEqual((owi.relationship_type, owi.start_date), ("government_assignment", "1942-11"))
        self.assertIsNone(owi.end_date)
        self.assertFalse(owi.last_civilian_pre_service)
        self.assertEqual(self.aff[P+"41-2"].start_date, "1943-03-02")
        self.assertTrue(self.aff["saul-steinberg-usnr-b912"].immediate_pre_oss)
        for key in (P+"41-3", P+"41-4", "saul-steinberg-new-yorker-b912"):
            self.assertEqual(self.aff[key].relationship_type, "professional_affiliation")
            self.assertIsNone(self.aff[key].end_date)

    def test_earlier_silk_role_and_qualified_caa_departure(self):
        silk = self.aff["henry-stehli-silks-b911"]
        self.assertEqual(silk.claim_confidence, "high")
        self.assertFalse(silk.immediate_pre_oss or silk.last_civilian_pre_service)
        self.assertIsNone(silk.end_date)
        caa = self.aff["estelle-steinacker-cptd-b912"]
        self.assertEqual(caa.identity_confidence, "probable")
        self.assertIsNone(caa.end_date)

    def test_reserve_intake_does_not_become_active_duty_or_work_departure(self):
        for row in (28,33,37):
            card = self.aff[P+f"{row}-1"]
            self.assertEqual(card.role_title, "Enlisted Reserve Corps intake")
            self.assertFalse(card.immediate_pre_oss or card.last_civilian_pre_service)
            self.assertIn("active duty reporting date unknown", card.date_precision)
        for key in ("jack-a-stein-occupation-b912","robert-l-stein-occupation-b912","frederick-e-steinbach-occupation-b912"):
            self.assertEqual(self.aff[key].relationship_type, "unknown")
            self.assertIsNone(self.aff[key].end_date)
