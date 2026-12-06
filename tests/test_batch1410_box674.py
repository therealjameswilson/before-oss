"""Scope and publication policy checks for the frozen Box 674 bundle."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1410_box674_closeout import OUT, ROWS, roles


class Batch1410Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)

    def test_box_continues_after_page_break(self):
        keys = {(407, row) for row in range(31, 47)} | {(408, 1), (408, 2)}
        self.assertEqual(set(ROWS), keys)
        attempts = self.bundle["research_attempts"]
        self.assertEqual(len({a["person_id"] for a in attempts}), len(keys))
        self.assertEqual({tuple(map(int, a["key"].split("-")[-2:])) for a in attempts}, keys)

    def test_unit_does_not_inherit_date_from_the_intake_card(self):
        entry, code, roster = roles((407, 34))
        self.assertEqual(entry["start"], "1943-03-10")
        self.assertIsNone(roster["start"])
        self.assertEqual(roster["support"], ("tenth",))
        self.assertFalse(roster["immediate"])
        self.assertIsNone(code["as_found"])

    def test_unbridged_leads_do_not_attach_occupations(self):
        for key in ((407, 33), (407, 35), (407, 37), (407, 38), (407, 42), (408, 2)):
            with self.subTest(key=key):
                self.assertFalse(roles(key))

    def test_government_assignment_does_not_date_insurer_relationships(self):
        _, war = roles((407, 44))
        self.assertEqual(war["kind"], "government_assignment")
        self.assertEqual(war["basis"], "temporal_relation_uncertain")
        self.assertFalse(war["immediate"] or war["last"])
        self.assertFalse(any(a["key"].startswith("forrest-sanborn-") for a in self.bundle["affiliations"]))
