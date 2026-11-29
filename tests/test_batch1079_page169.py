import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1079_page169_bundle import DECISIONS, OUTPUT, ROWS, build_bundle


class Page169CohortTest(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_exact_cohort_preserves_earlier_attempts(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {7, 9, 13, 18, 21, 25, 31, 32, 36, 39, 42, 43})
        self.assertEqual(len(self.bundle.research_attempts), 34)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        self.assertEqual({p.person_id for p in self.bundle.person_updates}, {r[0] for r in ROWS.values()})

    def test_volunteer_and_student_are_separate_from_employment(self):
        self.assertEqual({a.person_id: a.relationship_type for a in self.bundle.affiliations},
                         {ROWS[4][0]: "volunteer", ROWS[20][0]: "student"})
        self.assertFalse(any(a.employer_name_status or a.immediate_pre_oss or a.last_civilian_pre_service
                             for a in self.bundle.affiliations))

    def test_plausible_gilstrap_and_namesake_leads_do_not_generate_affiliations(self):
        for n in (5, 8, 15, 17, 40, 46):
            self.assertNotIn(ROWS[n][0], {a.person_id for a in self.bundle.affiliations})
        with DECISIONS.open(encoding="utf-8", newline="") as handle:
            decision, = csv.DictReader(handle)
        self.assertEqual(decision["decision"], "plausible")
        self.assertTrue(all(any(s.support_type == "supports" for s in c.sources) for c in self.bundle.claims))
