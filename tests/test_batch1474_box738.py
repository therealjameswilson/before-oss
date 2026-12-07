import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1474_box738_closeout import OUT, P, PINS, ROWS, roles


class Box738ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs = {a.key: a for a in cls.bundle.affiliations}
        cls.claims = {c.key: c for c in cls.bundle.claims}
        cls.attempts = {a.key: a for a in cls.bundle.research_attempts}

    def test_all_17_filings_and_two_distinct_richard_profiles(self):
        self.assertEqual(set(ROWS), set(range(15, 32)))
        self.assertEqual(len({a.person_id for a in self.attempts.values()}), 17)
        self.assertNotEqual(self.attempts[P + "attempt-20"].person_id, self.attempts[P + "attempt-21"].person_id)
        self.assertEqual(roles(20), [])
        enlisted, = roles(21)
        self.assertEqual(enlisted["grade"], "medium")
        self.assertIn("variant Staple", enlisted["statement"])
        self.assertFalse(enlisted["immediate"])

    def test_code_992_withdraws_unestablished_student_status(self):
        legacy = self.affs["bernard-n-stanziola-row17-occupation-b908"]
        self.assertEqual(legacy.publication_status, "rejected")
        self.assertIsNone(legacy.occupation)
        self.assertIsNone(legacy.end_date)
        for row in (17, 24):
            intake, = roles(row)
            self.assertEqual(PINS[row][1], "992")
            self.assertEqual(intake["kind"], "military_assignment")
            self.assertFalse(intake["last"])

    def test_dated_cyril_and_marion_candidates_do_not_publish(self):
        for slug in ("cyril-survey", "cyril-news", "marion-hampton"):
            key = P + slug
            self.assertEqual(self.affs[key].publication_status, "needs_review")
            self.assertEqual(self.claims[key + "-claim"].claim_confidence, "low")
        self.assertEqual(self.affs[P + "cyril-survey"].start_date, "1936")

    def test_reported_wwi_service_not_an_oss_transfer(self):
        service, = roles(23)
        self.assertEqual(service["grade"], "medium")
        self.assertIsNone(service["start"])
        self.assertFalse(service["immediate"])
        self.assertFalse(service["last"])

    def test_independent_suffix_strengthens_starahs_identity(self):
        pid = self.attempts[P + "attempt-24"].person_id
        update = next(p for p in self.bundle.person_updates if p.person_id == pid)
        self.assertEqual(update.identity_status, "high_confidence")
        self.assertIn("John J. Starahs Jr.", update.name_variants)
        self.assertIn("yearbook", update.identity_evidence)
