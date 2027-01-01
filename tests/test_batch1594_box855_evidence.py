import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box855EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box855-closeout_batch-1594_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {
            int(re.search(r"p\. 515 row (\d+);", attempt.query_text).group(1)): person
            for attempt, person in zip(cls.bundle.research_attempts, cls.bundle.person_updates, strict=True)
        }
        cls.roles = {a.key:a for a in cls.bundle.affiliations}
        cls.claims = {c.key:c for c in cls.bundle.claims}

    def test_all_rows_and_distinct_wronski_records(self):
        self.assertEqual(set(self.cases), set(range(9,40)))
        self.assertEqual(len({person.person_id for person in self.cases.values()}),31)
        self.assertNotEqual(self.cases[15].person_id,self.cases[16].person_id)
        self.assertTrue(all(person.personnel_file_reviewed is None for person in self.cases.values()))

    def test_wright_positions_overlap_without_inferred_transfer(self):
        self.assertEqual(self.cases[10].identity_status,"high_confidence")
        roles = [self.roles[f"b1594-box855-10-{i}"] for i in range(1,6)]
        self.assertEqual(len({a.organization_key for a in roles}),5)
        self.assertEqual([a.relationship_type for a in roles],
                         ["employment","employment","government_assignment","employment","employment"])
        self.assertTrue(all(not(a.immediate_pre_oss or a.last_civilian_pre_service) for a in roles))
        self.assertTrue(all(a.end_date is None for a in roles))
        self.assertIn("leave",roles[0].date_precision)
        self.assertEqual(roles[4].publication_status,"publish_qualified")

    def test_wuchinich_named_employer_is_verified_but_not_last(self):
        role = self.roles["george-wuchinich-fairbanks-morse"]
        self.assertEqual((role.employer_name_status,role.claim_confidence),("named","high"))
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        claim = self.claims["last-civilian-george-wuchinich-fairbanks-morse"]
        self.assertEqual(claim.claim_type,"other_pre_oss_affiliation")
        self.assertIn(("b1594-box855-cmu","supports"),{(s.source_key,s.support_type) for s in claim.sources})

    def test_columbia_professorship_does_not_establish_oss_transfer(self):
        role = self.roles["john-wuorinen-columbia-b1025"]
        self.assertEqual(role.claim_confidence,"high")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertEqual(self.claims["civilian-john-wuorinen-b1025"].publication_status,"needs_review")

    def test_wriston_candidate_only_and_london_role_distinguished(self):
        self.assertEqual(self.cases[11].identity_status,"probable")
        self.assertTrue(self.cases[11].replace_name_variants)
        self.assertEqual(self.roles["walter-wriston-army-b1025"].publication_status,"publish_qualified")
        london = self.roles["arthur-wurtmann-navy-b1025"]
        self.assertIn("Naval Attaché",london.organization_name_as_found)
        self.assertEqual(london.relationship_type,"military_assignment")
        self.assertFalse(london.last_civilian_pre_service)

    def test_intake_and_obituary_do_not_supply_precise_dates_or_named_school(self):
        for name in ("conrad-wronski","edward-c-wuinee","frederic-l-wunderlich","stanley-a-wyka"):
            role = self.roles[f"{name}-army-occupation-b1025"]
            self.assertIsNone(role.organization_key)
            self.assertIsNone(role.start_date)
            self.assertIsNone(role.end_date)
        wylie = self.roles["betty-wylie-general-mills-b1025"]
        self.assertEqual(wylie.publication_status,"publish_qualified")
        self.assertIsNone(wylie.end_date)


if __name__ == "__main__":
    unittest.main()
