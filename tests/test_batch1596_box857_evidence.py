import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box857EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box857-closeout_batch-1596_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {
            tuple(map(int,re.search(r"page (\d+) row (\d+);",attempt.query_text).groups())): update
            for attempt, update in zip(cls.bundle.research_attempts, cls.bundle.person_updates, strict=True)
        }
        cls.roles = {role.key:role for role in cls.bundle.affiliations}
        cls.claims = {claim.key:claim for claim in cls.bundle.claims}

    def test_scope_skips_neighboring_abe_yanches_filing(self):
        expected={(516,n) for n in range(24,30)}|{(516,n) for n in range(31,47)}|{(517,n) for n in range(1,16)}
        self.assertEqual(set(self.cases),expected)
        self.assertEqual(len({u.person_id for u in self.cases.values()}),37)
        self.assertTrue(all(u.personnel_file_reviewed is None for u in self.cases.values()))

    def test_teaching_venue_is_not_converted_to_employment(self):
        role = self.roles["sannosuke-yamamoto-navy-league-b1026"]
        self.assertEqual(role.relationship_type,"professional_affiliation")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertIsNone(role.end_date)
        claim = self.claims["navy-league-sannosuke-yamamoto-b1026"]
        self.assertIn(("b1596-box857-penn","supports"),{(s.source_key,s.support_type) for s in claim.sources})

    def test_manzanar_editorial_role_does_not_establish_pay(self):
        role = self.roles["b1596-box857-28-1"]
        self.assertEqual((role.organization_name_as_found,role.relationship_type),("Manzanar Free Press","unknown"))
        self.assertEqual(role.publication_status,"publish_qualified")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertFalse(self.roles["tomomasa-yamazaki-navy-school-b1026"].last_civilian_pre_service)

    def test_yanaga_dates_do_not_assert_first_or_final_affiliation(self):
        fbis = self.roles["chitoshi-yanaga-fbis-b1026"]
        berkeley = self.roles["chitoshi-yanaga-berkeley-b1026"]
        self.assertFalse(fbis.immediate_pre_oss)
        self.assertFalse(berkeley.last_civilian_pre_service)
        self.assertEqual(berkeley.claim_confidence,"high")
        self.assertEqual(self.cases[516,29].research_status,"verified_employer_found")

    def test_yarrow_earlier_practice_is_separate_from_government_appointment(self):
        role = self.roles["b1596-box857-44-1"]
        self.assertEqual(role.relationship_type,"self_employment")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertEqual(role.end_date,"1938-01")
        self.assertFalse(any("Sullivan" in (r.organization_name_as_found or "") for r in self.roles.values()))

    def test_yavis_schooling_is_qualified_and_conflicting_middle_initial_is_preserved(self):
        self.assertEqual(self.cases[517,5].identity_status,"probable")
        self.assertIsNone(self.cases[517,5].name_variants)
        claim = self.claims["b1596-box857-yavis-probable-identity"]
        self.assertIsNone(claim.affiliation_key)
        self.assertIn("Constantine C.",claim.claim_text)
        for name in ("b1596-box857-5-1","b1596-box857-5-2"):
            self.assertEqual(self.roles[name].relationship_type,"student")
            self.assertEqual(self.roles[name].publication_status,"publish_qualified")

    def test_yarmey_conflict_is_not_turned_into_an_occupation(self):
        person = self.cases[516,39]
        self.assertEqual(person.identity_status,"conflicting")
        self.assertTrue(all(r.person_id!=person.person_id for r in self.roles.values()))


if __name__ == "__main__":
    unittest.main()
