import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1073_page163_bundle import DECISIONS, OUTPUT, ROWS, build_bundle


class Page163Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_one_first_attempt_per_unstarted_profile(self):
        expected = {pid for pid, _, _ in ROWS.values()}
        self.assertEqual(len(self.bundle.research_attempts), 44)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, expected)
        self.assertEqual({u.person_id for u in self.bundle.person_updates}, expected)
        self.assertFalse({37, 46} & ROWS.keys())

    def test_shared_or_unverified_variants_never_inherit_jobs(self):
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            decisions = list(csv.DictReader(handle))
        self.assertEqual(len(decisions), 12)
        self.assertEqual(sum(d["decision"] == "plausible" for d in decisions), 3)
        people = {ROWS[row][0] for row in (6, 22, 33)}
        self.assertTrue(people.isdisjoint(a.person_id for a in self.bundle.affiliations))
        gary = next(c for c in self.bundle.claims if c.person_id == ROWS[6][0])
        self.assertEqual((gary.claim_type, gary.publication_status), ("identity", "publish_qualified"))

    def test_army_categories_are_dated_observations_not_employers(self):
        self.assertEqual(len(self.bundle.affiliations), 9)
        for affiliation in self.bundle.affiliations:
            self.assertIsNone(affiliation.organization_key)
            self.assertEqual(affiliation.pre_oss_temporal_basis, "temporal_relation_uncertain")
            self.assertEqual(affiliation.claim_confidence, "medium")
