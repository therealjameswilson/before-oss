"""Checked Box 703 career evidence and publication boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1439_box703_closeout import OUT, ROWS, roles


class Batch1439Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_27_filings_receive_separate_reviews(self):
        self.assertEqual(set(ROWS),{(423,r) for r in range(23,47)}|{(424,r) for r in range(1,4)})
        self.assertEqual(len(self.bundle.research_attempts),27)
        self.assertEqual(len({u.person_id for u in self.bundle.person_updates}),27)

    def test_shepardson_preserves_documented_historical_roles_without_guessing_immediacy(self):
        records=roles((423,27))
        by_org={a["as_found"]:a for a in records}
        ship=by_org["United States Shipping Board"]
        self.assertEqual((ship["start"],ship["end"]),("1917-05-02","1918-08-15"))
        self.assertEqual(by_org["International Railways of Central America"]["role"],"Vice president")
        self.assertEqual(by_org["Bates International Bag Co."]["kind"],"employment")
        self.assertEqual(by_org["Council on Foreign Relations"]["kind"],"professional_affiliation")
        self.assertEqual(by_org["Harvard Law School"]["kind"],"student")
        self.assertFalse(any(a["immediate"] or a["last"] for a in records))

    def test_shera_qualified_predecessor_retains_documented_civilian_assignment(self):
        loc,=[a for a in self.bundle.affiliations if a.key=="jesse-shera-library-congress-b867"]
        self.assertEqual(loc.role_title,"Supervisor, Census Library Project")
        self.assertTrue(loc.last_civilian_pre_service)
        self.assertFalse(loc.immediate_pre_oss)
        coi,=[a for a in roles((423,35)) if a["org"]=="coi-org"]
        self.assertEqual((coi["grade"],coi["kind"],coi["start"]),("medium","government_assignment","1941"))
        old,=[c for c in self.bundle.claims if c.key=="immediate-jesse-h-shera-b867"]
        self.assertEqual((old.claim_confidence,old.publication_status),("low","needs_review"))
        scripps,=[a for a in self.bundle.affiliations if a.key=="jesse-shera-scripps-b867"]
        self.assertIsNone(scripps.end_date)
        self.assertIn("1938 or 1940",scripps.date_precision)

    def test_card_outcomes_keep_variant_unrelated_card_and_reserve_entry_distinct(self):
        self.assertFalse(roles((423,36)))
        self.assertFalse(roles((423,40)))
        self.assertEqual(roles((423,28))[1]["kind"],"student")
        self.assertIn("code304",roles((423,28))[1]["support"])
        reserve,messenger=roles((423,43))
        self.assertIn("Enlisted Reserve Corps",reserve["role"])
        self.assertEqual(reserve["start"],"1943-02-17")
        self.assertIsNone(messenger["org"])
