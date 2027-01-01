import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box858EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box858-closeout_batch-1597_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {
            tuple(map(int,re.search(r"page (\d+) row (\d+);",attempt.query_text).groups())): person
            for attempt, person in zip(cls.bundle.research_attempts, cls.bundle.person_updates, strict=True)
        }
        cls.roles = {role.key:role for role in cls.bundle.affiliations}
        cls.claims = {claim.key:claim for claim in cls.bundle.claims}

    def test_all_box_rows_and_separate_yoshida_entries(self):
        self.assertEqual(set(self.cases),{(517,n) for n in range(16,47)}|{(518,1),(518,2)})
        self.assertEqual(len({person.person_id for person in self.cases.values()}),33)
        self.assertNotEqual(self.cases[517,33].person_id,self.cases[517,34].person_id)
        self.assertTrue(all(person.personnel_file_reviewed is None for person in self.cases.values()))

    def test_yeiser_has_named_employer_with_contemporary_support(self):
        first = self.roles["b1597-box858-16-1"]
        self.assertEqual((first.organization_name_as_found,first.employer_name_status,first.claim_confidence),
                         ("Cincinnati Enquirer","named","high"))
        self.assertFalse(first.immediate_pre_oss or first.last_civilian_pre_service)
        claim = self.claims[first.key+"-claim"]
        self.assertEqual({s.source_key for s in claim.sources if s.support_type=="supports"},
                         {"b1597-box858-radio","b1597-box858-yeiser-uc"})
        earlier = self.roles["b1597-box858-16-2"]
        self.assertEqual((earlier.organization_name_as_found,earlier.claim_confidence),("Rudolf Wurlitz Company","medium"))
        self.assertIsNone(earlier.start_date)

    def test_yempuku_employment_guard_volunteers_and_oss_transfer_not_conflated(self):
        self.assertEqual(self.roles["ralph-yempuku-university-hawaii-b1027"].relationship_type,"employment")
        self.assertIsNone(self.roles["ralph-yempuku-university-hawaii-b1027"].end_date)
        self.assertTrue(self.roles["ralph-yempuku-442-rct-b1027"].immediate_pre_oss)
        self.assertEqual(self.roles["b1597-box858-18-1"].relationship_type,"student")
        self.assertEqual(self.roles["b1597-box858-18-2"].relationship_type,"military_assignment")
        self.assertEqual(self.roles["b1597-box858-18-3"].relationship_type,"volunteer")

    def test_yerkes_work_and_education_without_unproven_firm_or_transfer(self):
        self.assertEqual(self.roles["david-yerkes-yale-b1027"].role_title,"Architecture student")
        role = self.roles["b1597-box858-21-2"]
        self.assertEqual((role.start_date,role.end_date,role.employer_name_status),("1936","1941","unnamed"))
        self.assertIsNone(role.organization_key)
        self.assertFalse(self.roles["david-yerkes-army-engineers-b1027"].immediate_pre_oss)

    def test_yinkley_deputy_and_yoshihashi_compiler_are_qualified(self):
        deputy = self.roles["b1597-box858-24-1"]
        writer = self.roles["b1597-box858-35-1"]
        self.assertEqual((deputy.role_title,deputy.claim_confidence),("Deputy","medium"))
        self.assertFalse(deputy.immediate_pre_oss)
        self.assertEqual(writer.relationship_type,"professional_affiliation")
        self.assertFalse(writer.last_civilian_pre_service)

    def test_padded_and_conflicting_cards_do_not_invent_occupations(self):
        self.assertEqual(self.cases[517,26].identity_status,"probable")
        self.assertEqual(self.cases[517,46].identity_status,"conflicting")
        uncertain = {self.cases[p].person_id for p in ((517,26),(517,46))}
        self.assertTrue(uncertain.isdisjoint(r.person_id for r in self.roles.values()))


if __name__=="__main__":
    unittest.main()
