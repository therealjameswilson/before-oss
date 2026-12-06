"""Check the evidence boundaries of the full Box 680 import."""
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1416_box680_closeout import OUT, ROWS, roles


class Batch1416Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)
        cls.affiliations = {a["key"]: a for a in cls.bundle["affiliations"]}
        cls.claims = {c["key"]: c for c in cls.bundle["claims"]}

    def test_entire_printed_box_was_reviewed(self):
        self.assertEqual(set(ROWS), {(410, r) for r in range(28, 47)} | {(411, r) for r in range(1, 12)})
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}), 30)
        self.assertEqual(Counter(u["research_status"] for u in self.bundle["person_updates"]),
                         dict(conflicting_sources=3, documented_prewar_employer_found=2, needs_identity_review=6,
                              needs_temporal_review=9, occupation_only_found=1, requires_archival_review=8,
                              verified_employer_found=1))

    def test_sawyer_conflict_is_not_a_merge(self):
        self.assertFalse(roles(410, 30))
        start = self.affiliations["charles-h-sawyer-army-b841"]
        self.assertEqual(start["start_date"], "1944-05-12")
        self.assertEqual(roles(410, 29)[1]["start"], "1943-06-21")
        self.assertIn("full protected field", self.claims["identity-charles-w-sawyer-conflict-b841"]["claim_text"])
        self.assertFalse(roles(410, 38))

    def test_civilian_pathways_do_not_assert_last_employer(self):
        oil = self.affiliations["alan-scaife-gulf-oil-b841"]
        self.assertIsNone(oil["start_date"])
        self.assertIn("1942", oil["date_precision"])
        self.assertFalse(oil["last_civilian_pre_service"] or oil["immediate_pre_oss"])
        self.assertEqual(roles(410, 44)[0]["kind"], "student")
        law = self.affiliations["vincent-scamporino-lawyer-b841"]
        self.assertFalse(law["immediate_pre_oss"])
        self.assertIsNone(law["end_date"])

    def test_student_employment_and_training_remain_distinct(self):
        records = {r["org"]: r for r in roles(411, 6)}
        self.assertEqual(records["geosurvey"]["kind"], "government_assignment")
        self.assertEqual(records["burnham"]["kind"], "employment")
        self.assertEqual(records["daily"]["kind"], "professional_affiliation")
        self.assertEqual(records["capitol"]["start"], "1939-06")
        self.assertEqual(records["marines"]["kind"], "military_assignment")
        self.assertEqual(records["army"]["start"], "1942-12")
        self.assertFalse(any(r["last"] or r["immediate"] for r in records.values()))
        self.assertFalse(roles(411, 9))
