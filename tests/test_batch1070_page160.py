import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1070_page160_bundle import DECISIONS, OUTPUT, ROWS, build_bundle


class Page160Test(unittest.TestCase):
    def setUp(self):
        bundle = build_bundle()
        self.assertEqual(bundle, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(bundle)

    def test_every_new_person_has_one_saved_attempt(self):
        self.assertEqual(len(self.bundle.research_attempts), 43)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts},
                         {person_id for person_id, _, _ in ROWS.values()})
        self.assertEqual(len(self.bundle.person_updates), 43)
        self.assertNotIn(7, ROWS)
        galione = next(c for c in self.bundle.claims if c.person_id == ROWS[6][0])
        self.assertTrue(any("rows 6 and 7" in (ref.locator_override or "") for ref in galione.sources))

    def test_board_occupation_and_army_affiliation_have_separate_claims(self):
        gallo = [a for a in self.bundle.affiliations if a.person_id == ROWS[44][0]]
        self.assertEqual({(a.occupation, a.relationship_type) for a in gallo},
                         {("waiter", "unknown"), (None, "military_assignment")})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in gallo))
        self.assertTrue(all(a.claim_confidence == "confirmed" for a in gallo))
        self.assertTrue(all(any(ref.source_key.endswith("-board") for ref in c.sources)
                            for c in self.bundle.claims if c.person_id == ROWS[44][0]))

    def test_candidate_conflicts_are_preserved_without_transferring_roles(self):
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            decisions = list(csv.DictReader(handle))
        self.assertEqual(len(decisions), 19)
        self.assertEqual(sum(row["decision"] == "conflicting" for row in decisions), 1)
        self.assertEqual(sum(row["decision"] == "plausible" for row in decisions), 5)
        excluded = {ROWS[row][0] for row in (8, 18, 20, 21, 29, 30, 31, 38)}
        self.assertTrue(excluded.isdisjoint(a.person_id for a in self.bundle.affiliations))
