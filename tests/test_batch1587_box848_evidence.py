import json
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Box848EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research" / "evidence-box848-closeout_batch-1587_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = json.loads(path.read_text(encoding="utf-8"))
        cls.aff = {a["key"]: a for a in cls.bundle["affiliations"]}
        cls.claims = {c["key"]: c for c in cls.bundle["claims"]}
        cls.people = dict(zip(range(26, 43), cls.bundle["person_updates"], strict=True))

    def test_complete_printed_cohort_and_resumable_attempts(self):
        EvidenceBundle.model_validate(self.bundle)
        attempts = self.bundle["research_attempts"]
        self.assertEqual(len({a["person_id"] for a in attempts}), 17)
        self.assertTrue(all(a["attempt_number"] == 2 or a["key"].endswith("-39") for a in attempts))
        self.assertEqual(next(a for a in attempts if a["key"].endswith("-39"))["attempt_number"], 4)

    def test_fha_is_earlier_employment_not_a_transfer(self):
        job = self.aff["b1587-box848-28-1"]
        self.assertEqual(job["organization_name_as_found"], "Federal Housing Administration")
        self.assertEqual(job["relationship_type"], "employment")
        self.assertEqual(job["claim_confidence"], "high")
        self.assertFalse(job["last_civilian_pre_service"] or job["immediate_pre_oss"])
        self.assertIsNone(job["end_date"])
        self.assertEqual(self.people[28]["research_status"], "documented_prewar_employer_found")

    def test_athens_is_student_research_with_qualified_identity(self):
        role = self.aff["b1587-box848-36-1"]
        self.assertEqual(self.people[36]["identity_status"], "probable")
        self.assertEqual(role["relationship_type"], "student")
        self.assertEqual(role["publication_status"], "publish_qualified")
        self.assertEqual((role["start_date"], role["end_date"]), ("1937", "1938"))
        self.assertFalse(role["last_civilian_pre_service"] or role["immediate_pre_oss"])

    def test_otto_distinguishes_first_army_service_from_recall(self):
        self.assertTrue(self.aff["otto-wittmann-hyde-b1020"]["last_civilian_pre_service"])
        self.assertFalse(self.aff["otto-wittmann-portland-b1020"]["last_civilian_pre_service"])
        atc = self.aff["otto-wittmann-atc-b1020"]
        self.assertFalse(atc["immediate_pre_oss"])
        self.assertIsNone(atc["end_date"])
        self.assertEqual(self.claims["otto-wittmann-atc-immediate-b1020"]["claim_type"], "other_pre_oss_affiliation")
        self.assertEqual(self.aff["b1587-box848-37-1"]["relationship_type"], "professional_affiliation")

    def test_earlier_army_service_not_later_oss_role(self):
        pre = self.aff["peter-wludyka-army-b1020"]
        self.assertTrue(pre["immediate_pre_oss"])
        self.assertNotIn("Technician Fourth Grade", pre["role_title"])
        self.assertNotIn("clerk", pre["role_title"].lower())

    def test_candidate_employers_are_not_published(self):
        for number in (33, 39, 40, 41):
            self.assertEqual(self.people[number]["identity_status"], "unresolved")
            self.assertEqual(self.people[number]["research_status"], "needs_identity_review")
            self.assertFalse(any(a["person_id"] == self.people[number]["person_id"] for a in self.aff.values()))
