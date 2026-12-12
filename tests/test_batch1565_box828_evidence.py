"""Regression checks for Box 828 without using private source identifiers."""
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1565_box828_closeout import OUT, P, ROWS


class Box828EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts = {int(a.key.rsplit("-", 1)[1]): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}
        cls.claims = {c.key: c for c in cls.bundle.claims}
        cls.affiliations = {a.key: a for a in cls.bundle.affiliations}

    def test_preserves_cross_box_link_and_two_distinct_robert_west_filings(self):
        self.assertEqual(len(self.people), 23)
        self.assertEqual(set(self.attempts), {r for _, r in ROWS})
        self.assertEqual(self.attempts[12].attempt_number, 3)
        self.assertIn("p. 494", self.attempts[12].query_text)
        self.assertIn("p. 499", self.attempts[1].query_text)
        self.assertTrue(all(a.attempt_number == 2 for r,a in self.attempts.items() if r != 12))
        self.assertNotEqual(self.attempts[27].person_id, self.attempts[28].person_id)
        for r in (27,28):
            self.assertEqual(self.people[self.attempts[r].person_id].identity_status, "ambiguous")

    def test_gazettes_separate_earlier_service_from_reserve_status(self):
        earlier, reserve = (self.affiliations[P + f"41-{r}"] for r in (1,2))
        self.assertEqual(earlier.organization_key, reserve.organization_key)
        self.assertIn("Reserve", reserve.role_title)
        self.assertIsNone(earlier.end_date)
        self.assertIsNone(reserve.start_date)
        self.assertFalse(earlier.immediate_pre_oss)
        self.assertFalse(reserve.immediate_pre_oss)
        later = self.affiliations["guy-westmacott-grenadier-guards-b1008"]
        self.assertIsNone(later.end_date)
        self.assertNotIn(later.publication_status, ("published", "publish_qualified"))

    def test_logan_weston_candidate_does_not_turn_study_into_employment(self):
        weston = self.people[self.attempts[44].person_id]
        self.assertEqual(weston.identity_status, "probable")
        self.assertEqual(weston.research_status, "needs_identity_review")
        school = self.affiliations[P + "44-1"]
        self.assertEqual(school.relationship_type, "student")
        self.assertEqual(school.organization_name_as_found, "Transylvania Bible School")
        self.assertEqual(school.publication_status, "publish_qualified")
        self.assertFalse(school.last_civilian_pre_service)
        self.assertFalse(self.affiliations[P + "44-2"].immediate_pre_oss)
        self.assertEqual(self.affiliations[P + "44-2"].start_date, "1941-01")

    def test_westgard_grade_conflict_remains_explicit(self):
        w = self.people[self.attempts[38].person_id]
        self.assertEqual(w.identity_status, "confirmed")
        self.assertEqual(w.research_status, "conflicting_sources")
        c = self.claims["identity-arthur-westgard-rank-conflict-b1008"]
        self.assertEqual(c.publication_status, "conflicting")


if __name__ == "__main__":
    unittest.main()
