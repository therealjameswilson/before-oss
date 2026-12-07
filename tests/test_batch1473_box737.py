import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1473_box737_closeout import MISSES, OUT, P, PINS, ROWS, roles


class Box737ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts = {a.key: a for a in cls.bundle.research_attempts}
        cls.claims = {c.key: c for c in cls.bundle.claims}

    def test_two_pages_cover_24_distinct_people(self):
        self.assertEqual(set(ROWS), {(443, r) for r in range(37, 47)} | {(444, r) for r in range(1, 15)})
        self.assertEqual(len(self.attempts), 24)
        self.assertEqual(len({a.person_id for a in self.attempts.values()}), 24)

    def test_same_name_and_protected_field_misses_do_not_create_affiliations(self):
        self.assertIn((444, 7), MISSES)
        self.assertIn((444, 8), MISSES)
        self.assertNotEqual(self.attempts[P + "attempt-7"].person_id, self.attempts[P + "attempt-8"].person_id)
        self.assertEqual(roles((444, 7)), [])
        self.assertEqual(roles((444, 8)), [])
        self.assertEqual(roles((444, 11)), [])

    def test_capture_is_not_employment_or_a_direct_transfer(self):
        captivity, = roles((444, 4))
        self.assertEqual(captivity["kind"], "unknown")
        self.assertIsNone(captivity["org"])
        self.assertFalse(captivity["immediate"])
        self.assertFalse(captivity["last"])
        self.assertIn("does not establish a direct transfer", captivity["timing"])

    def test_exact_cards_supply_intake_not_employment_dates(self):
        for k in PINS:
            intake, = roles(k)
            self.assertEqual(intake["kind"], "military_assignment")
            self.assertTrue(intake["start"])
            self.assertFalse(intake["immediate"])
        occupation = self.claims["occupation-carl-t-stanley-b907"]
        self.assertIn("oilers of machinery", occupation.claim_text)
        self.assertIn("does not date civilian employment", occupation.temporal_assessment)

    def test_frank_stanton_cbs_candidate_remains_private(self):
        frank = self.claims["candidate-frank-stanton-cbs-b908"]
        self.assertEqual(frank.publication_status, "needs_review")
        self.assertEqual(frank.claim_confidence, "low")
        self.assertTrue({P + "loc", P + "billboard"} <= {s.source_key for s in frank.sources})
