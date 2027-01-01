import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box851EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box851-closeout_batch-1590_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {}
        for attempt, person in zip(cls.bundle.research_attempts,cls.bundle.person_updates,strict=True):
            page, row = map(int,re.search(r"page (\d+) row (\d+);",attempt.query_text).groups())
            cls.cases[page,row] = person
        cls.roles = {a.key:a for a in cls.bundle.affiliations}
        cls.claims = {c.key:c for c in cls.bundle.claims}

    def test_exact_cohort_and_distinct_richards(self):
        self.assertEqual(set(self.cases),{(512,r) for r in range(21,47)}|{(513,r) for r in range(1,9)})
        self.assertEqual(len({v.person_id for v in self.cases.values()}),34)
        self.assertEqual(self.cases[512,39].identity_status,"ambiguous")
        self.assertEqual(self.cases[512,40].identity_status,"confirmed")

    def test_fortune_employment_is_earlier_and_cited(self):
        claim = self.claims["b1590-box851-41-1-claim"]
        role = self.roles[claim.affiliation_key]
        self.assertEqual(self.cases[512,41].identity_status,"high_confidence")
        self.assertEqual(role.employer_name_status,"named")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertEqual(role.publication_status,"published")
        self.assertIn(("b1590-box851-fortune","supports"),{(s.source_key,s.support_type) for s in claim.sources})
        self.assertIn(("b1590-box851-wood-oss","context_only"),{(s.source_key,s.support_type) for s in claim.sources})
        self.assertEqual(self.roles["b1590-box851-41-2"].relationship_type,"professional_affiliation")

    def test_name_conflicts_have_no_public_occupation_or_new_identity_link(self):
        for pos in ((512,37),(513,5)):
            self.assertEqual(self.cases[pos].identity_status,"conflicting")
            self.assertEqual(self.cases[pos].research_status,"conflicting_sources")
        self.assertIsNone(self.roles["philip-h-wood-army-occupation-row37-b1022"].occupation)
        for key in ("identity-philip-h-wood-row37-b1022","occupation-philip-h-wood-row37-b1022"):
            self.assertEqual(self.claims[key].publication_status,"conflicting")

    def test_woodard_student_is_not_named_employment(self):
        role = self.roles["william-l-woodard-army-occupation-b1023"]
        self.assertEqual(role.relationship_type,"student")
        self.assertIsNone(role.organization_key)
        self.assertIsNone(role.start_date)
        self.assertIsNone(role.employer_name_status)
        self.assertNotIn("actor",self.claims["occupation-william-l-woodard-b1023"].claim_text)

    def test_locator_citations_do_not_claim_jacket_review(self):
        sources = [s for s in self.bundle.sources if "-file-" in s.key]
        self.assertEqual(len(sources),5)
        self.assertTrue(all("no file contents examined" in s.locator.lower() for s in sources))
        self.assertTrue(all(u.personnel_file_reviewed is None and u.personnel_file_digitized is None for u in self.cases.values()))
