"""Freeze the 23-row Box 668 scope and evidence/chronology distinctions."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1404_box668_closeout import OUT, ROWS, roles


class Batch1404Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)

    def test_scope_and_marine_note(self):
        self.assertEqual(set(ROWS), {23, 24, *range(26, 47)})
        self.assertEqual(ROWS[24][2], "Marine")
        self.assertEqual(ROWS[33][0], "Wima Russell")
        self.assertEqual(len(self.bundle["research_attempts"]), 23)
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}), 23)

    def test_civilian_roles_neither_backdate_title_nor_join_date(self):
        war, = roles(36)
        self.assertTrue(war["immediate"])
        self.assertEqual(war["kind"], "employment")
        self.assertNotIn("secretary", war["role"].lower())
        herald, pm = roles(41)
        self.assertEqual((herald["org"], pm["org"]), ("herald", "pm"))
        self.assertFalse(herald["immediate"])
        self.assertTrue(pm["immediate"])
        self.assertIsNone(pm["end"])
        civilians = [p for p in self.bundle["person_updates"] if p.get("personnel_category")=="civilian_professional_or_administrative_grade"]
        self.assertEqual(len(civilians), 2)
        self.assertTrue(all(p["commissioned_officer"] is False for p in civilians))

    def test_saturated_name_probe_does_not_erase_exact_intake(self):
        intake, civilian = roles(31)
        self.assertEqual(intake["start"], "1940-09-16")
        self.assertEqual(civilian["kind"], "unknown")
        self.assertIsNone(civilian["org"])
        self.assertFalse(roles(40))
        self.assertFalse(roles(44))

    def test_arbitrary_end_dates_removed_and_organizations_preserved(self):
        for key in ("charles-russhon-nbc-b829", "charles-russhon-republic-b829", "alexander-russo-pratt-b829"):
            affiliation, = (a for a in self.bundle["affiliations"] if a["key"] == key)
            self.assertIsNone(affiliation["end_date"])
            self.assertTrue(affiliation["organization_key"])
        self.assertTrue(all(role["basis"] == "temporal_relation_uncertain" for role in roles(35)))
