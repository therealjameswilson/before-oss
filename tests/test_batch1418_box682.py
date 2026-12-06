"""Test Box 682 evidence boundaries and the reviewed two-filing identity."""
import csv
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1418_box682_closeout import ALIAS, CANON, DECISIONS, OUT, ROWS, roles, review_rows


class Batch1418Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text())

    def test_box_boundary_and_cross_box_review(self):
        self.assertEqual(set(ROWS), {(411, r) for r in range(37, 47)} |
                         {(412, r) for r in range(1, 17)} | {(412, 18)})
        self.assertEqual(len(self.bundle.research_attempts), 27)
        self.assertNotIn(ALIAS, {a.person_id for a in self.bundle.research_attempts})
        cross_review, = (a for a in self.bundle.research_attempts if a.person_id == CANON)
        self.assertIn("Hildegarde R Scheibe", cross_review.query_text)

    def test_recorded_identity_review_and_obsolete_claim_suppression(self):
        with DECISIONS.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))[1:]
        self.assertEqual([tuple(r) for r in rows], review_rows())
        self.assertEqual(rows[0][:3], ["person_entity", ALIAS, "merge_into:" + CANON])
        self.assertEqual(Counter({("claim", "rejected"): 3, ("affiliation", "rejected"): 2}),
                         Counter((r[0], r[2]) for r in rows[1:]))
        linked, = (c for c in self.bundle.claims if c.key.endswith("marsales-scheibe-link"))
        self.assertEqual((linked.person_id, linked.claim_confidence, len(linked.sources)), (CANON, "high", 5))
        uw, = (a for a in self.bundle.affiliations if a.key == "hildegarde-r-marsales-uw-b1041")
        self.assertEqual((uw.relationship_type, uw.start_date, uw.pre_oss_temporal_basis), ("employment", "1943", "probable_immediate"))
        self.assertTrue(uw.last_civilian_pre_service)
        self.assertTrue(all(a["kind"] == "student" and not a["immediate"] for a in roles(411, 44)))

    def test_research_support_does_not_become_university_employment(self):
        graz, bristol = roles(411, 43)
        self.assertEqual((graz["kind"], graz["start"], graz["end"]), ("employment", "1936", "1938"))
        self.assertEqual((bristol["kind"], bristol["start"], bristol["end"]), ("professional_affiliation", "1939", "1940"))
        self.assertIsNone(bristol["field"])
        self.assertFalse(any(a["last"] for a in roles(411, 41) + roles(411, 43)))

    def test_orthography_and_late_or_mismatched_records(self):
        self.assertIn("transposing two adjacent letters", ROWS[(412, 6)][8])
        self.assertIn("rejoining them yields the printed Scheur", ROWS[(412, 12)][8])
        for coord in ((411, 38), (411, 46), (412, 11), (412, 14), (412, 15), (412, 16)):
            self.assertFalse(roles(*coord))
        for coord in ((412, 5), (412, 6), (412, 8), (412, 12)):
            date, occupation = roles(*coord)
            self.assertEqual(date["kind"], "military_assignment")
            self.assertIsNone(occupation["org"])
