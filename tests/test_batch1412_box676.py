"""Evidence and non-merger regression tests for Box 676."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1412_box676_closeout import OUT, PAIR, ROWS, roles


class Batch1412Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)

    def test_scope_includes_exactly_one_companion_record(self):
        self.assertEqual(set(ROWS), set(range(25, 42)))
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}), 18)
        self.assertEqual(len(self.bundle["person_updates"]), 18)

    def test_three_initials_do_not_override_the_direct_interview(self):
        entry, training, occupation = roles(41)
        self.assertEqual(entry["start"], "1942-05-18")
        self.assertEqual(training["role"], "Infantry basic training")
        self.assertIsNone(training["start"])
        self.assertEqual(occupation["role"], "Waiter")
        self.assertIsNone(occupation["org"])
        self.assertFalse(any(r["immediate"] or r["last"] for r in roles(41)))

    def test_reserve_and_conflict_preserve_limits(self):
        entry, job = roles(35)
        self.assertIn("activation", entry["timing"])
        self.assertIsNone(job["org"])
        self.assertFalse(roles(39))
        self.assertEqual(roles(37)[1]["kind"], "student")

    def test_possible_variant_preserves_both_profiles_and_claim_boundaries(self):
        group = [u for u in self.bundle["person_updates"] if u.get("possible_duplicate_group") == PAIR]
        self.assertEqual(len({u["person_id"] for u in group}), 2)
        self.assertEqual({u["identity_status"] for u in group}, {"unresolved", "high_confidence"})
        self.assertFalse({u["person_id"] for u in group} & {a["person_id"] for a in self.bundle["affiliations"]})
