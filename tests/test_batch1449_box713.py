"""Prevent incorrectly attributed appointments and career evidence in Box 713."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1449_box713_closeout import (
    CARDS, DANIEL, HANS, OUT, PIERRE, ROWS, roles,
)


class Batch1449Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_a_review_for_each_index_filing(self):
        self.assertEqual(len(ROWS),32)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),32)
        self.assertEqual(len(CARDS),12)

    def test_alfred_filings_keep_different_context_and_civilian_categories(self):
        entry_a, occupation_a = roles((428,38))
        entry_b, occupation_b = roles((428,39))
        self.assertEqual((entry_a["org"],entry_b["org"]),("army","erc"))
        self.assertIn("Mechanics",occupation_a["role"])
        self.assertEqual(occupation_b["kind"],"student")
        self.assertIsNone(occupation_b["org"])

    def test_damaged_and_post_oss_cards_do_not_supply_public_pre_oss_roles(self):
        self.assertFalse(roles(PIERRE))
        self.assertFalse(roles(DANIEL))
        revised, = (a for a in self.bundle.affiliations if a.key=="pierre-simon-us-army-b878")
        self.assertEqual(revised.claim_confidence,"medium")
        self.assertFalse(revised.immediate_pre_oss)
        self.assertFalse(any(roles((429,r)) for r in (3,4,5,6,13,16)))

    def test_hans_retains_documented_employment_but_no_immediate_claim(self):
        league, degree, berlin, stettin, liegnitz, dean = roles(HANS)
        self.assertEqual(league["kind"],"professional_affiliation")
        self.assertEqual(degree["kind"],"student")
        self.assertEqual(berlin["kind"],"employment")
        self.assertIsNone(berlin["start"])
        self.assertEqual(stettin["org"],liegnitz["org"])
        self.assertEqual(liegnitz["start"],"1931-07")
        self.assertEqual(dean["basis"],"temporal_relation_uncertain")
        teaching, = (a for a in self.bundle.affiliations if a.key=="hans-simons-new-school-b878")
        self.assertEqual(teaching.start_date,"1935")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_three_joseph_conflicts_are_not_merged(self):
        claims = [c for c in self.bundle.claims if c.key.startswith("conflict-joseph-simon-row-")]
        self.assertEqual(len({c.person_id for c in claims}),3)
        self.assertTrue(all(c.publication_status=="conflicting" for c in claims))
