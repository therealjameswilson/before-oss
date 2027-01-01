import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box853EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box853-closeout_batch-1592_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {}
        for attempt, person in zip(cls.bundle.research_attempts,cls.bundle.person_updates,strict=True):
            position = tuple(map(int,re.search(r"page (\d+) row (\d+);",attempt.query_text).groups()))
            cls.cases[position] = person
        cls.roles = {a.key:a for a in cls.bundle.affiliations}
        cls.claims = {c.key:c for c in cls.bundle.claims}

    def test_full_cohort_no_implicit_namesake_merger(self):
        expected = {(513,r) for r in range(41,47)}|{(514,r) for r in range(1,26)}
        self.assertEqual(set(self.cases),expected)
        self.assertEqual(len({r.person_id for r in self.cases.values()}),31)
        self.assertEqual(self.cases[513,43].identity_status,"ambiguous")

    def test_woolverton_civilian_work_distinguished_from_named_employer(self):
        company = self.roles["woolverton-new-york-transfer-b1023"]
        farm = self.roles["woolverton-family-farms-b1023"]
        self.assertEqual(company.employer_name_status,"named")
        self.assertFalse(company.last_civilian_pre_service)
        self.assertEqual(farm.relationship_type,"unknown")
        self.assertIsNone(farm.employer_name_status)
        self.assertFalse(farm.last_civilian_pre_service)
        self.assertEqual(self.cases[513,45].research_status,"verified_employer_found")

    def test_woolverton_two_army_periods_do_not_infer_a_transfer(self):
        self.assertEqual(self.roles["b1592-box853-45-1"].relationship_type,"student")
        self.assertEqual(self.roles["b1592-box853-45-2"].relationship_type,"military_assignment")
        self.assertFalse(self.roles["woolverton-us-army-b1023"].immediate_pre_oss)
        self.assertEqual(self.claims["army-william-woolverton-b1023"].claim_type,"other_pre_oss_affiliation")

    def test_workum_stage_credit_not_payroll_or_confirmed_index_identity(self):
        self.assertEqual(self.cases[514,8].identity_status,"probable")
        self.assertTrue(self.cases[514,8].replace_name_variants)
        self.assertEqual(self.cases[514,8].name_variants,["Workum, Emily H"])
        role = self.roles["b1592-box853-8-1"]
        self.assertEqual(role.relationship_type,"professional_affiliation")
        self.assertIsNone(role.organization_key)
        self.assertEqual(role.publication_status,"publish_qualified")

    def test_wrachford_army_conflict_retains_locator_but_not_occupation(self):
        self.assertEqual(self.cases[514,22].identity_status,"conflicting")
        self.assertEqual(self.cases[514,22].research_status,"conflicting_sources")
        role = self.roles["george-e-wrachford-army-occupation-b1024"]
        self.assertEqual(role.publication_status,"conflicting")
        self.assertIsNone(role.occupation)
        sources = self.claims["identity-george-e-wrachford-b1024"].sources
        self.assertIn("b1592-box853-file-203233611",{s.source_key for s in sources})

    def test_army_intake_date_is_not_a_civilian_work_interval(self):
        for key in ("lothar-wortman-army-occupation-b1024","william-r-wooters-army-occupation-b1024"):
            role = self.roles[key]
            self.assertIsNone(role.end_date)
            self.assertEqual(role.pre_oss_temporal_basis,"temporal_relation_uncertain")
            self.assertIsNone(role.organization_key)
