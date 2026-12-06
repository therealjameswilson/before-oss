"""Scope, evidence and non-employer policy in Box 675."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1411_box675_closeout import OUT, ROWS, roles


class Batch1411Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)

    def test_preserves_every_box_filing(self):
        self.assertEqual(set(ROWS), set(range(3, 25)))
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}), 22)
        self.assertEqual(len(self.bundle["person_updates"]), 22)

    def test_sands_confirmed_identity_does_not_make_education_employment(self):
        role, princeton, harvard = roles(19)
        self.assertEqual(role["kind"], "military_assignment")
        self.assertEqual(princeton["kind"], "student")
        self.assertEqual(harvard["kind"], "student")
        for link in (role, princeton, harvard):
            self.assertEqual(link["grade"], "medium")
            self.assertFalse(link["immediate"] or link["last"])
        self.assertNotIn("National Bank", [a.get("organization_name_as_found") for a in self.bundle["affiliations"]])

    def test_code_and_college_music_are_not_named_employers(self):
        _, occupation, student, music = roles(17)
        self.assertIsNone(occupation["org"])
        self.assertEqual(student["kind"], "student")
        self.assertEqual(music["kind"], "professional_affiliation")
        self.assertTrue(all(not roles(r) for r in (5, 7, 9, 20, 21)))
