"""Box 677: retain evidence while correcting unsupported chronology."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1413_box677_closeout import OUT, PAIR, ROWS, roles


class Batch1413Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)

    def test_exact_printed_range_and_unique_attempts(self):
        self.assertEqual(set(ROWS), {(408,r) for r in range(42,47)} | {(409,r) for r in range(1,20)})
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}), 24)

    def test_cheeloo_is_documented_earlier_not_final(self):
        row, = (a for a in self.bundle["affiliations"] if a["key"]=="clyde-sargent-cheeloo-b838")
        self.assertFalse(row["immediate_pre_oss"])
        self.assertFalse(row["last_civilian_pre_service"])
        self.assertIsNone(row["end_date"])
        public, = (c for c in self.bundle["claims"] if c.get("affiliation_key")==row["key"]
                   and c["publication_status"]=="published")
        self.assertEqual(public["claim_type"], "other_pre_oss_affiliation")
        self.assertIn("Chengtu in 1941", public["claim_text"])
        self.assertIn("b1413-box677-hoover", {s["source_key"] for s in public["sources"]})

    def test_training_staff_observation_and_undated_company_are_qualified(self):
        person = roles((409,9))[0]
        self.assertEqual(person["kind"], "government_assignment")
        self.assertFalse(person["immediate"])
        staff, = (a for a in self.bundle["affiliations"] if a["key"]=="julia-sapp-central-flying-b838")
        self.assertIn("December 7, 1944", staff["date_precision"])
        self.assertIsNone(staff["end_date"])
        company = roles((409,13))[2]
        self.assertEqual(company["grade"], "medium")
        self.assertEqual(company["basis"], "temporal_relation_uncertain")
        self.assertIsNone(company["start"])

    def test_oil_filter_and_possible_namesake_boundaries(self):
        self.assertIsNone(roles((409,14))[1]["org"])
        self.assertEqual(roles((409,14))[1]["kind"], "unknown")
        for key in ((408,46),(409,1),(409,2),(409,5),(409,17)):
            self.assertFalse(roles(key))
        one, = (u for u in self.bundle["person_updates"] if u.get("possible_duplicate_group")==PAIR)
        self.assertEqual(one["research_status"], "occupation_only_found")
        self.assertEqual(len([c for c in self.bundle["claims"] if c["claim_confidence"]=="conflicting"]), 3)
