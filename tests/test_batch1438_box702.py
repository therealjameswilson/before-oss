"""Validate Box 702 identity, date and employer distinctions."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1438_box702_closeout import FIRM, FIRM_ID, OUT, ROWS, roles


class Batch1438Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_15_entities_reviewed_without_new_merges(self):
        self.assertEqual(set(ROWS),set(range(8,23)))
        self.assertEqual(len({a.person_id for a in self.bundle.person_updates}),15)
        self.assertEqual(len(self.bundle.research_attempts),15)

    def test_historical_firm_retains_id_and_only_last_civilian_role(self):
        org,=[o for o in self.bundle.organizations if o.organization_id==FIRM_ID]
        self.assertEqual((org.canonical_name,org.historical_name),(FIRM,FIRM))
        self.assertIn("Oppenheimer Wolff & Donnelly",org.aliases)
        row,=[a for a in self.bundle.affiliations if a.key=="gordon-shepard-oppenheimer-b866"]
        self.assertEqual((row.immediate_pre_oss,row.last_civilian_pre_service,row.end_date),(False,True,None))
        claim,=[c for c in self.bundle.claims if c.key=="immediate-gordon-shepard-b866"]
        self.assertEqual((claim.claim_confidence,claim.publication_status),("low","needs_review"))
        self.assertFalse(any(x["kind"]=="military_assignment" for x in roles(22)))

    def test_press_and_school_records_dont_turn_into_another_named_employer(self):
        brooklyn,press=roles(9)
        self.assertEqual(brooklyn["kind"],"student")
        self.assertEqual((press["kind"],press["field"],press["org"]),("employment","unnamed",None))
        self.assertFalse(press["immediate"] or press["last"])
        bridge,=[a for a in self.bundle.affiliations if a.key=="alfred-sheinwold-bridge-world-b866"]
        self.assertEqual((bridge.start_date,bridge.end_date),("1934",None))
        press_claim,=[c for c in self.bundle.claims if c.key=="occupation-alfred-sheinwold-newspaper-b866"]
        self.assertTrue(press_claim.affiliation_key.endswith("-9-2"))
        self.assertNotIn("9-2-claim",{c.key.rsplit("box702-",1)[-1] for c in self.bundle.claims})

    def test_corrected_student_code_and_distinct_reserve_event(self):
        _,student=roles(14)
        self.assertEqual(student["kind"],"student")
        self.assertIn("code304",student["support"])
        reserve,police=roles(18)
        self.assertEqual(reserve["start"],"1942-09-28")
        self.assertIn("Enlisted Reserve Corps",reserve["role"])
        self.assertIsNone(police["org"])
        self.assertNotIn("police department",police["role"].lower())
