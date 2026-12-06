"""Regression tests for the Box 711 evidence and its boundaries."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1447_box711_closeout import (
    CARDS, CHOON, MISSES, OUT, ROWS, SILSBY, STEVE, STELVIO, roles,
)


class Batch1447Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_three_page_segments_have_saved_reviews(self):
        self.assertEqual(set(ROWS),{(426,34),*((427,r) for r in range(37,47)),*((428,r) for r in range(1,10))})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),20)
        self.assertEqual(len(CARDS),9)
        self.assertTrue(all(not roles(pos) for pos in MISSES))

    def test_reserve_event_is_not_an_active_duty_date(self):
        army, student = roles((427,46))
        self.assertEqual(army["start"],"1942-12-04")
        self.assertEqual(army["org"],"erc")
        self.assertIn("not evidence of reporting to active duty",army["timing"])
        self.assertEqual(student["kind"],"student")
        self.assertIsNone(student["org"])
        self.assertEqual(student["support"],("army","code304"))

    def test_type_and_date_of_occupation_are_preserved(self):
        self.assertEqual(roles(STELVIO)[0]["basis"],"documented_prewar")
        self.assertEqual(roles((428,2))[0]["basis"],"temporal_relation_uncertain")
        self.assertIn("Compositors",roles((428,2))[1]["role"])
        self.assertFalse(any(a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_silianoff_college_is_qualified_and_not_transferred_to_sidianoff(self):
        _, richmond, minnesota = roles(STEVE)
        self.assertEqual(richmond["kind"],"student")
        self.assertEqual(richmond["grade"],"medium")
        self.assertEqual(minnesota["kind"],"military_assignment")
        self.assertFalse(minnesota["immediate"])
        self.assertEqual(minnesota["basis"],"temporal_relation_uncertain")
        self.assertFalse(any(u.person_id=="8f249653-ab5e-5f86-920f-f8c5f3e2dea1" for u in self.bundle.person_updates))
        self.assertFalse(roles(CHOON))

    def test_silsby_immediate_army_service_is_not_later_oss_school(self):
        immediate, = (a for a in self.bundle.affiliations if a.immediate_pre_oss)
        self.assertEqual(immediate.key,"silsby-us-army-immediate-b876")
        self.assertEqual(immediate.relationship_type,"military_assignment")
        self.assertEqual(immediate.end_date,"1943-06")
        self.assertEqual(immediate.claim_confidence,"confirmed")
        claim, = (c for c in self.bundle.claims if c.affiliation_key==immediate.key)
        self.assertEqual(claim.sources[0].source_key,"b1447-box711-p428-silsby-board")
        self.assertIn("within OSS",immediate.research_notes)
        self.assertFalse(roles(SILSBY))
