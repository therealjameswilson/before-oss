import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1069_page159_bundle import ARMY, OUTPUT, ROOT, ROWS, build_bundle


class Batch1069Page159Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def affiliations(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == ROWS[row][0]]

    def test_first_attempt_roster_preserves_prior_outcomes(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {2, 15, 40, 44})
        ids = {pid for pid, _, _ in ROWS.values()}
        self.assertEqual(len(ids), 42)
        self.assertEqual(ids, {u.person_id for u in self.bundle.person_updates})
        self.assertEqual(ids, {a.person_id for a in self.bundle.research_attempts})

    def test_code_categories_do_not_name_employers(self):
        path = ROOT / "research/army_review_decisions_2026-11-29_batch1069.csv"
        with path.open(newline="", encoding="utf-8") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len({d["target_id"] for d in decisions}), 14)
        self.assertEqual(sum(d["decision"] == "accepted" for d in decisions), 12)
        for row in ARMY:
            (observation,) = self.affiliations(row)
            self.assertIsNone(observation.organization_key)
            self.assertEqual(observation.publication_status, "publish_qualified")
            self.assertFalse(observation.immediate_pre_oss or observation.last_civilian_pre_service)
        for row in (5, 19, 20, 36):
            self.assertFalse(self.affiliations(row))

    def test_gaitz_army_induction_follows_oss_and_college_is_not_employer(self):
        (gaitz,) = self.affiliations(32)
        self.assertEqual((gaitz.organization_key, gaitz.relationship_type), ("map", "government_assignment"))
        self.assertEqual(gaitz.claim_confidence, "confirmed")
        self.assertFalse(gaitz.immediate_pre_oss or gaitz.last_civilian_pre_service)
        (student,) = self.affiliations(27)
        self.assertEqual((student.organization_key, student.relationship_type), ("bryant", "student"))
        self.assertFalse(self.affiliations(28))
        (private,) = [c for c in self.bundle.claims if c.person_id == ROWS[27][0] and "Anchin" in c.evidence_paraphrase]
        self.assertEqual(private.publication_status, "withheld_low_confidence")
