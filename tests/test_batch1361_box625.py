"""Guard Box 625's reviewed boundaries without requiring a private checkpoint."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1361_box625_closeout import CASES, LOUIS, PLUNKETT, PULPAN_ROW, PUNTMAN, PURNER, roles


class Box625Review(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box625-closeout_batch-1361_2026-12-05.json"
        self.bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))

    def test_full_cohort_and_bounds(self):
        self.assertEqual(set(CASES), {PLUNKETT} | set(range(38003, 38031)))
        self.assertEqual(len(self.bundle.person_updates), 29)
        attempt_people = {a.person_id for a in self.bundle.research_attempts}
        self.assertEqual(len(attempt_people), 29)
        self.assertEqual(attempt_people, {u.person_id for u in self.bundle.person_updates})
        self.assertFalse(roles(PLUNKETT))

    def test_unresolved_links_do_not_transfer_army_or_education(self):
        for row in (PULPAN_ROW, LOUIS, 38013):
            with self.subTest(row=row):
                attempt = next(a for a in self.bundle.research_attempts if a.key.endswith(f"-380-attempt-{row%100}"))
                self.assertFalse(any(a.person_id == attempt.person_id for a in self.bundle.affiliations))
        lead = next(c for c in self.bundle.claims if c.key.endswith("-identity-12"))
        self.assertEqual((lead.claim_confidence, lead.publication_status), ("low", "withheld_low_confidence"))

    def test_purner_joins_army_before_oss_but_not_the_patent_assignee(self):
        army, occupation, school = roles(PURNER)
        self.assertEqual((army["start"], army["basis"], army["grade"]), ("1942-01-20", "documented_prewar", "high"))
        self.assertEqual(occupation["role"], "Secretaries (Army civilian category)")
        self.assertIsNone(occupation["org"])
        self.assertEqual(school["grade"], "medium")
        self.assertFalse(school["immediate"])
        self.assertFalse(any(a.relationship_type in {"employment","self_employment"} for a in self.bundle.affiliations))

    def test_puntman_role_is_not_an_employment_or_oss_transfer(self):
        entry, = roles(PUNTMAN)
        self.assertEqual(entry["org"], "gdn")
        self.assertEqual(entry["kind"], "professional_affiliation")
        self.assertEqual(entry["basis"], "temporal_relation_uncertain")
        self.assertFalse(entry["immediate"])
        self.assertEqual(entry["grade"], "medium")


if __name__ == "__main__":
    unittest.main()
