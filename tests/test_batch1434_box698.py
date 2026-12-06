"""Guard the boundary between Box 698 identity and prior employment."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1434_box698_closeout import CODES, OUT, ROWS, roles


class Batch1434Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_filings_and_two_coded_occupations(self):
        self.assertEqual(set(ROWS),{(420,r) for r in range(40,47)}|{(421,r) for r in range(1,15)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),21)
        self.assertNotIn((420,43),CODES)
        for pos in CODES:
            assignment,classification=roles(pos)
            self.assertEqual((assignment["kind"],classification["kind"]),("military_assignment","unknown"))
            self.assertIsNone(classification["org"])

    def test_shaheen_has_one_earlier_named_employer_not_oil_or_last_job(self):
        a=[r for r in self.bundle.affiliations if r.person_id=="c8ed2783-9177-526e-969c-33b714aff89f"]
        employer,=[r for r in a if r.relationship_type=="employment"]
        self.assertEqual(employer.organization_name_as_found,"Banking Department, State of Illinois")
        self.assertEqual(employer.employer_name_status,"named")
        self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in a))
        self.assertEqual(sum(r.relationship_type=="student" for r in a),2)

    def test_binder_remains_civilian_and_army_and_shallcross_chronology_distinct(self):
        binder,=[r for r in self.bundle.affiliations if r.key=="kurt-schaffenberger-binder-b861"]
        self.assertTrue(binder.last_civilian_pre_service)
        self.assertFalse(binder.immediate_pre_oss)
        self.assertEqual(roles((420,45))[0]["kind"],"student")
        for role in roles((421,9)):
            self.assertEqual((role["kind"],role["grade"],role["immediate"]),("military_assignment","medium",False))

    def test_shamsee_commendation_does_not_become_an_employer_or_date(self):
        claim,=[c for c in self.bundle.claims if c.key=="identity-muddassir-shamsee-b862"]
        self.assertIsNone(claim.affiliation_key)
        self.assertEqual([s.support_type for s in claim.sources if s.source_key.endswith("shamsee-study")],["context_only"])
