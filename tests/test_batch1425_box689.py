"""Test Box 689's date, identity and evidence boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1425_box689_closeout import CARDS, CODES, OUT, ROWS, roles


class Batch1425Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_each_printed_filing_gets_its_own_review(self):
        self.assertEqual(set(ROWS), {(415, r) for r in range(26, 47)} | {(416, r) for r in range(1, 4)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 24)
        self.assertEqual((ROWS[415,38][1], ROWS[415,39][1]), ("T/4", "T/5"))
        self.assertEqual((ROWS[415,36][0], ROWS[415,45][0]), ("Audrey B Schultz", "Audrey B Schulz"))

    def test_budd_dated_payroll_roles_are_not_last_civilian_designations(self):
        selznick, wanger, goldwyn, paramount, college = roles((415, 28))
        self.assertEqual((selznick["org"], selznick["role"]), ("selznick", "Junior screenwriter"))
        self.assertIn("autobio", selznick["support"])
        self.assertEqual((wanger["org"], wanger["kind"], wanger["field"]), ("wanger", "employment", "named"))
        self.assertIn("wanger", wanger["support"])
        self.assertIn("autobio", wanger["support"])
        self.assertEqual((goldwyn["org"], goldwyn["support"]), ("goldwyn", ("dartmouth", "latimes")))
        self.assertIn("city", goldwyn["context"])
        self.assertEqual((paramount["grade"], college["kind"]), ("medium", "student"))
        self.assertTrue(all(not r["last"] and not r["immediate"] for r in (selznick, wanger, goldwyn, paramount, college)))

    def test_fort_hunt_and_chicago_are_military_and_education(self):
        fort, = roles((415, 27))
        student, = roles((415, 29))
        self.assertEqual((fort["kind"], fort["start"], fort["immediate"]), ("military_assignment", "1939-10", False))
        self.assertEqual((student["kind"], student["role"], student["last"]), ("student", "Journalism student before Marine Corps enlistment", False))

    def test_army_conflict_and_unusable_codes_do_not_feed_occupations(self):
        self.assertEqual(CARDS[415,39][0], "name_conflict")
        self.assertEqual(ROWS[415,39][4:6], ("conflicting", "conflicting_sources"))
        self.assertFalse(roles((415, 39)))
        self.assertEqual(len(roles((415, 32))), 1)
        self.assertEqual(len(roles((415, 38))), 1)
        for pos in CODES:
            entry, occupation = roles(pos)
            self.assertFalse(entry["immediate"])
            self.assertEqual((occupation["kind"], occupation["grade"], occupation["org"]), ("unknown", "medium", None))

    def test_ignac_nara_lead_and_earlier_roles_stay_qualified(self):
        self.assertEqual(ROWS[415,40][4], "probable")
        self.assertIn("entry220", ROWS[415,40][6])
        items = roles((415, 40))
        self.assertEqual([e["kind"] for e in items], ["government_assignment", "professional_affiliation"])
        self.assertTrue(all(e["grade"] == "medium" and not e["last"] for e in items))
        sources = [s for s in self.bundle.sources if s.key.endswith("-entry220")]
        self.assertEqual(len(sources), 1)
        self.assertIn("WN#25798", sources[0].archival_identifier)
