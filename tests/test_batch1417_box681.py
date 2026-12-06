"""Check the evidence boundaries of the full Box 681 closeout."""
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1417_box681_closeout import OUT, ROWS, roles


class Batch1417Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)
        cls.affs = {a["key"]: a for a in cls.bundle["affiliations"]}

    def test_printed_rows_and_notes(self):
        self.assertEqual(set(ROWS), set(range(12, 37)))
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}), 25)
        self.assertEqual({r: v[2] for r,v in ROWS.items() if v[2]}, {23: "French"})
        self.assertFalse(roles(23))

    def test_schaffenberger_named_studio_only_for_last_civilian_employer(self):
        binder = self.affs["kurt-schaffenberger-binder-b843"]
        self.assertTrue(binder["last_civilian_pre_service"])
        self.assertFalse(binder["immediate_pre_oss"])
        self.assertEqual(binder["claim_confidence"], "high")
        self.assertIn("Fawcett was a publisher client", binder["research_notes"])
        pratt, machine, special = roles(28)
        self.assertEqual(pratt["kind"], "student")
        self.assertEqual(machine["field"], "unnamed")
        self.assertFalse(machine["last"])
        self.assertEqual(special["kind"], "military_assignment")

    def test_army_postings_have_bounded_inferences(self):
        self.assertEqual(roles(12)[0]["start"], "1942-10-23")
        self.assertIn("Boot and shoe manufacturing", roles(12)[1]["role"])
        self.assertEqual(roles(13)[0]["start"], "1943-05-29")
        self.assertEqual(len(roles(33)), 4)
        self.assertFalse(any(a["immediate"] for a in roles(33)))
        self.assertTrue(all(a["org"] is None for a in (roles(r)[1] for r in (12,13,33,34,36))))
        self.assertEqual(self.affs["franklin-schaffner-navy-b843"]["pre_oss_temporal_basis"], "probable_immediate")

    def test_namesakes_and_close_fields_do_not_satisfy_identity(self):
        self.assertEqual(ROWS[15][5], "unresolved")
        self.assertFalse(roles(15))
        self.assertFalse(roles(18))
        self.assertFalse(roles(20))
        self.assertFalse(roles(31))
