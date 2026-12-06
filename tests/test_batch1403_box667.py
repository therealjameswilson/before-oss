"""Regression checks for the frozen Box 667 review and its public policy."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1403_box667_closeout import OUT, ROWS, roles


class Batch1403Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)

    def test_scope_follows_box_not_contiguous_page_segment(self):
        self.assertEqual(set(ROWS), {*range(4, 23), 25})
        attempts = self.bundle["research_attempts"]
        self.assertEqual({int(a["key"].split("-")[-1]) for a in attempts}, set(ROWS))
        self.assertEqual(len({a["person_id"] for a in attempts}), 20)
        self.assertEqual(len(self.bundle["person_updates"]), 20)

    def test_disputed_insurer_does_not_count_as_immediate_or_last(self):
        claim, = (c for c in self.bundle["claims"] if c["key"] == "last-civilian-robert-rushin-b828")
        self.assertEqual(claim["publication_status"], "conflicting")
        self.assertIn("Home Life Insurance", claim["claim_text"])
        self.assertIn("The Home Insurance Company", claim["claim_text"])
        role, = (a for a in self.bundle["affiliations"] if a["key"] == claim["affiliation_key"])
        self.assertIsNone(role["end_date"])
        self.assertFalse(role["immediate_pre_oss"])
        self.assertFalse(role["last_civilian_pre_service"])
        self.assertEqual(role["publication_status"], "publish_qualified")

    def test_ambiguous_and_postwar_cards_do_not_feed_prewar_roles(self):
        self.assertTrue(all(not roles(r) for r in (8, 9, 15, 17, 18, 19, 21, 25)))
        rusdal, = roles(10)
        self.assertEqual(rusdal["kind"], "military_assignment")
        self.assertFalse(rusdal["immediate"])
        self.assertFalse(rusdal["last"])
        self.assertEqual(rusdal["start"], "1942-11-25")

    def test_ruppel_distinguishes_the_federal_appointment_and_press_jobs(self):
        roles_ = roles(7)
        self.assertEqual({r["org"] for r in roles_}, {"nydn", "narcotics", "chicago", "cbs", "nyamerican", "nyjournal"})
        treasury, = (r for r in roles_ if r["org"] == "narcotics")
        self.assertEqual(treasury["kind"], "government_assignment")
        self.assertFalse(treasury["last"])
        last, = (a for a in self.bundle["affiliations"] if a["key"] == "louis-ruppel-crowell-collier-b828")
        self.assertTrue(last["last_civilian_pre_service"])
        self.assertFalse(last["immediate_pre_oss"])
