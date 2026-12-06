"""Verify Box 690's qualified career evidence and exact auxiliary-field boundary."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1426_box690_closeout import CARDS, CODES, OUT, ROWS, WAAC, roles


class Batch1426Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_review_is_complete_without_collapsing_same_names(self):
        self.assertEqual(set(ROWS), set(range(4, 31)))
        self.assertEqual(len({r.person_id for r in self.bundle.research_attempts}), 27)
        self.assertEqual(ROWS[9][0:2], ROWS[10][0:2])
        self.assertEqual(ROWS[9][4:6], ("conflicting", "conflicting_sources"))
        self.assertFalse(roles(9) or roles(21))

    def test_schuyler_auxiliary_bridge_and_grade_boundaries(self):
        self.assertEqual(WAAC[:3], (13, "name_agrees", "170343"))
        self.assertEqual(ROWS[13][1], "1ST SG")
        self.assertEqual(ROWS[13][4], "high_confidence")
        entry, occupation = roles(13)
        self.assertEqual((entry["org"], entry["start"], entry["immediate"]), ("waac", "1943-03-17", False))
        self.assertEqual((occupation["kind"], occupation["org"], occupation["grade"]), ("unknown", None, "medium"))
        self.assertIn("except bank cashiers", occupation["role"])

    def test_no_pre_oss_role_from_postwar_or_namesake_cards(self):
        self.assertEqual(CARDS[14][1], "021145")
        self.assertFalse(roles(14) or roles(9))
        self.assertFalse(roles(11))
        self.assertEqual(ROWS[14][-1], ["Jerome C. Chuyler"])
        for row in CODES:
            _, occupation = roles(row)
            self.assertIsNone(occupation["org"])
            self.assertFalse(occupation["last"])

    def test_nber_revision_keeps_dates_and_citations_separate(self):
        role, = roles(7)
        self.assertEqual((role["kind"], role["end"]), ("student", "1938"))
        nber, = (a for a in self.bundle.affiliations if a.key == "sam-schurr-nber-b852")
        self.assertEqual((nber.start_date, nber.end_date, nber.employer_name_status), ("1939", None, "named"))
        self.assertTrue(nber.immediate_pre_oss and nber.last_civilian_pre_service)
        updated = [c for c in self.bundle.claims if c.affiliation_key == nber.key]
        self.assertEqual(len(updated), 2)
        for c in updated:
            front, = (s for s in c.sources if s.source_key.endswith("nber-front"))
            self.assertEqual(front.support_type, "context_only")
            self.assertIn("December 1943", c.temporal_assessment)

    def test_schwarzschild_candidate_earlier_roles_remain_qualified(self):
        self.assertEqual(ROWS[22][4], "probable")
        frankfurt, berlin, radio = roles(22)
        self.assertEqual((frankfurt["org"], berlin["org"], radio["org"]), ("anzeiger", "tage", "voices"))
        self.assertTrue(all(i["grade"] == "medium" and not i["immediate"] for i in (frankfurt, berlin, radio)))
        self.assertEqual((radio["kind"], radio["field"]), ("professional_affiliation", None))
        self.assertIn("June 13", radio["timing"])
