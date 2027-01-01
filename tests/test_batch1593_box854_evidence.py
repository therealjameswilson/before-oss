import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box854EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box854-closeout_batch-1593_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {}
        for attempt, person in zip(cls.bundle.research_attempts,cls.bundle.person_updates,strict=True):
            position = tuple(map(int,re.search(r"page (\d+) row (\d+);",attempt.query_text).groups()))
            cls.cases[position] = person
        cls.roles = {a.key:a for a in cls.bundle.affiliations}
        cls.claims = {c.key:c for c in cls.bundle.claims}

    def test_entire_cohort_and_separate_robert_filings(self):
        expected = {(514,r) for r in range(26,47)}|{(515,r) for r in range(1,9)}
        self.assertEqual(set(self.cases), expected)
        self.assertEqual(len({r.person_id for r in self.cases.values()}),29)
        self.assertEqual(self.cases[515,6].identity_status,"conflicting")
        self.assertEqual(self.cases[515,7].identity_status,"conflicting")
        self.assertEqual(self.cases[515,8].identity_status,"ambiguous")

    def test_mission_employment_has_documentary_sources_and_is_qualified(self):
        role = self.roles["b1593-box854-35-1"]
        self.assertEqual(self.cases[514,35].identity_status,"probable")
        self.assertEqual(role.relationship_type,"employment")
        self.assertEqual(role.employer_name_status,"named")
        self.assertEqual(role.publication_status,"publish_qualified")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        support = {s.source_key for s in self.claims[role.key+"-claim"].sources if s.support_type=="supports"}
        self.assertEqual(support,{"b1593-box854-zirinsky","b1593-box854-phs"})

    def test_columbia_is_student_and_the_transition_is_not_certain(self):
        role = self.roles["edwin-wright-columbia-student-b1024"]
        self.assertEqual(role.relationship_type,"student")
        self.assertEqual(role.pre_oss_temporal_basis,"probable_immediate")
        self.assertIsNone(role.employer_name_status)
        self.assertFalse(role.last_civilian_pre_service)

    def test_name_and_box_candidates_do_not_become_verified_file_ids(self):
        for pos in ((514,35),(514,40)):
            self.assertIsNone(self.cases[pos].nara_catalog_id)
            self.assertIsNone(self.cases[pos].personnel_file_reviewed)
        ids = {s.key:s.archival_identifier for s in self.bundle.sources if "file-lead" in s.key}
        self.assertEqual(set(ids),{"b1593-box854-file-lead-edwin","b1593-box854-file-lead-john"})
        self.assertTrue(all(v.startswith("Candidate NAID ") for v in ids.values()))

    def test_mundy_occupation_not_attributed_to_conflicting_cards(self):
        self.assertEqual(self.cases[515,1].identity_status,"conflicting")
        role = self.roles["mundy-p-wright-army-occupation-b1025"]
        self.assertIsNone(role.occupation)
        self.assertEqual(role.publication_status,"conflicting")
        evidence = self.claims["identity-mundy-p-wright-b1025"].sources
        self.assertIn(("b1593-box854-army","contradicts"),{(s.source_key,s.support_type) for s in evidence})

    def test_reserve_card_retains_only_code_when_definitions_differ(self):
        role = self.roles["charles-e-wright-jr-army-occupation-b1024"]
        self.assertIn("category 678",role.occupation)
        self.assertIsNone(role.start_date)
        self.assertIsNone(role.end_date)
        self.assertEqual(role.pre_oss_temporal_basis,"temporal_relation_uncertain")
