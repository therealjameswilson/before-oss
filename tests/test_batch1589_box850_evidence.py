import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box850EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box850-closeout_batch-1589_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = json.loads(path.read_text(encoding="utf-8"))
        cls.actors = {u["person_id"]:u for u in cls.bundle["person_updates"]}
        cls.roles = {a["key"]:a for a in cls.bundle["affiliations"]}
        cls.attempts = {}
        for a in cls.bundle["research_attempts"]:
            page,row = map(int,re.search(r"PDF p\. (\d+) row (\d+);",a["query_text"]).groups())
            cls.attempts[page,row] = a

    def test_cohort_and_scoped_attempts(self):
        EvidenceBundle.model_validate(self.bundle)
        expected = {(511,9)}|{(511,n) for n in range(30,47)}|{(512,n) for n in range(1,21)}
        self.assertEqual(set(self.attempts),expected)
        self.assertEqual(len(self.bundle["research_attempts"]),38)
        self.assertEqual(self.attempts[511,34]["attempt_number"],3)

    def test_library_is_last_civilian_not_immediate_pre_oss(self):
        role = self.roles["peter-wolkonsky-library-congress-b1021"]
        self.assertEqual(role["role_title"],"Photoduplication Service employee")
        self.assertTrue(role["last_civilian_pre_service"])
        self.assertFalse(role["immediate_pre_oss"])
        self.assertEqual(role["publication_status"],"published")
        self.assertIsNone(role["end_date"])
        self.assertTrue(self.roles["peter-wolkonsky-army-intelligence-b1021"]["immediate_pre_oss"])

    def test_milton_earlier_employer_not_named_or_immediate(self):
        role = self.roles["b1589-box850-33-2"]
        self.assertEqual(role["relationship_type"],"employment")
        self.assertEqual(role["employer_name_status"],"unnamed")
        self.assertFalse(role["last_civilian_pre_service"] or role["immediate_pre_oss"])
        self.assertFalse(self.roles["milton-wolff-army-b1021"]["immediate_pre_oss"])

    def test_oss_file_pointer_does_not_claim_digitized_or_reviewed(self):
        direct = [a for a in self.actors.values() if "nara_catalog_id" in a]
        self.assertEqual(len({a["nara_catalog_id"] for a in direct}),15)
        self.assertTrue(all("personnel_file_digitized" not in a and "personnel_file_reviewed" not in a for a in direct))
        pak = self.actors[self.attempts[512,8]["person_id"]]
        self.assertEqual(pak["nara_catalog_id"],"203233506")
        self.assertEqual(pak["research_status"],"occupation_only_found")

    def test_shen_and_shew_stay_distinct(self):
        left,right = [self.actors[self.attempts[512,n]["person_id"]] for n in (13,14)]
        self.assertNotEqual(left["person_id"],right["person_id"])
        self.assertEqual(left["identity_status"],"conflicting")
        self.assertEqual(right["identity_status"],"conflicting")
        self.assertIn("nara_catalog_id",left)
        self.assertNotIn("nara_catalog_id",right)
