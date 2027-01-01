import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box856EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box856-closeout_batch-1595_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {
            tuple(map(int,re.search(r"page (\d+) row (\d+);", attempt.query_text).groups())): person
            for attempt, person in zip(cls.bundle.research_attempts, cls.bundle.person_updates, strict=True)
        }
        cls.roles = {role.key:role for role in cls.bundle.affiliations}
        cls.claims = {claim.key:claim for claim in cls.bundle.claims}

    def test_preserves_all_rows_and_literal_placeholder(self):
        expected = {(515,n) for n in range(40,47)} | {(516,n) for n in range(1,24)} | {(516,30)}
        self.assertEqual(set(self.cases),expected)
        self.assertEqual(len({p.person_id for p in self.cases.values()}),31)
        self.assertEqual(self.cases[516,8].identity_status,"ambiguous")
        self.assertNotEqual(self.cases[515,44].person_id,self.cases[515,46].person_id)

    def test_wylly_oss_roster_does_not_date_a_prior_marine_assignment(self):
        role = self.roles["richard-wylly-usmc-b1025"]
        self.assertFalse(role.immediate_pre_oss)
        self.assertEqual(role.publication_status,"needs_review")
        self.assertEqual(self.cases[515,42].research_status,"needs_temporal_review")
        self.assertTrue(any(ref.source_key.endswith("-usmc")
                            for ref in self.claims["identity-richard-wylly-b1025"].sources))
        self.assertFalse(any("Lord & Thomas" in (r.organization_name_as_found or "") for r in self.roles.values()))

    def test_wynberg_payslip_dates_not_inferred_and_yaffe_not_employee(self):
        pfizer = self.roles["hans-wynberg-pfizer-b1025"]
        self.assertEqual((pfizer.claim_confidence,pfizer.employer_name_status),("high","named"))
        self.assertIsNone(pfizer.start_date)
        self.assertIsNone(pfizer.end_date)
        refs = self.claims["pfizer-hans-wynberg-b1025"].sources
        self.assertEqual({s.source_key for s in refs if s.support_type=="supports"},
                         {"b1595-box856-cen","b1595-box856-feringa"})
        harvard = self.roles["sumner-yaffe-harvard-student-b1026"]
        self.assertEqual(harvard.relationship_type,"student")
        self.assertIsNone(harvard.end_date)
        self.assertIsNone(harvard.employer_name_status)

    def test_yahanda_roles_are_not_equated_with_employment_or_an_oss_transfer(self):
        committee = self.roles["b1595-box856-16-1"]
        block = self.roles["teizo-yahanda-gila-b1026"]
        for role in (committee,block):
            self.assertEqual(role.relationship_type,"unknown")
            self.assertEqual(role.pre_oss_temporal_basis,"temporal_relation_uncertain")
            self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        business = self.roles["teizo-yahanda-self-employed-b1026"]
        self.assertFalse(business.last_civilian_pre_service)
        self.assertEqual((business.organization_name_as_found,business.claim_confidence),("Sunset Cleaners","medium"))
        self.assertIn(("b1595-box856-carmel","supports"),{
            (s.source_key,s.support_type) for s in self.claims["self-employed-teizo-yahanda-b1026"].sources
        })
        self.assertEqual(self.cases[516,16].identity_status,"probable")

    def test_named_candidates_are_cited_without_assigning_employer_or_army_card(self):
        for pos,key,citation in (
            ((515,46),"wyner-lead","geneva"),((516,23),"yamamoto-lead","pacific"),
        ):
            claim = self.claims["b1595-box856-"+key]
            self.assertEqual(claim.person_id,self.cases[pos].person_id)
            self.assertEqual(claim.claim_type,"identity")
            self.assertIsNone(claim.affiliation_key)
            self.assertIn(("b1595-box856-"+citation,"supports"),
                          {(s.source_key,s.support_type) for s in claim.sources})
        self.assertEqual(self.cases[516,23].identity_status,"ambiguous")

    def test_surname_differences_do_not_overwrite_the_index(self):
        for pos,key in (((516,10),"charles-w-yacin"),((516,30),"abe-yanches")):
            role = self.roles[key+"-army-occupation-b1026"]
            self.assertEqual(self.cases[pos].identity_status,"high_confidence")
            self.assertIsNone(self.cases[pos].name_variants)
            self.assertEqual(role.publication_status,"publish_qualified")
            self.assertIsNone(role.organization_key)
        self.assertEqual(self.cases[516,11].identity_status,"unresolved")

    def test_army_collection_id_is_not_a_checked_individual_locator(self):
        self.assertTrue(all("file-1263923" not in s.key for s in self.bundle.sources))
        self.assertTrue(all(u.personnel_file_reviewed is None for u in self.cases.values()))
        self.assertEqual(sum("-file-" in s.key for s in self.bundle.sources),8)


if __name__ == "__main__":
    unittest.main()
