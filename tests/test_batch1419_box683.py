"""Verify Box 683's public evidence and safeguards against over-attribution."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1419_box683_closeout import ARMY_ROLES, CODES, OUT, P, ROWS, roles


class Batch1419Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text())

    def test_printed_cohort_and_duplicate_profiles(self):
        self.assertEqual(set(ROWS), set(range(19, 43)))
        self.assertEqual(len(self.bundle.research_attempts), 24)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 24)
        self.assertEqual(ROWS[21][:2], ("Robert M Schiff", ""))
        self.assertEqual(ROWS[22][:2], ("Robert M Schiff", "PFC"))
        self.assertEqual(ROWS[29][:2], ("B P Schinchirimini", ""))
        self.assertFalse(roles(21))
        self.assertTrue(roles(22))

    def test_reserve_entries_and_civilian_categories_are_not_employers(self):
        self.assertEqual(len(ARMY_ROLES), 10)
        self.assertEqual(len(CODES), 7)
        for row in ARMY_ROLES:
            military, *other = roles(row)
            self.assertEqual(military["kind"], "military_assignment")
            self.assertFalse(military["immediate"])
            for record in other:
                self.assertEqual((record["kind"], record["org"], record["grade"]), ("unknown", None, "medium"))
                self.assertFalse(record["last"])
        for row in (26, 31):
            self.assertEqual(roles(row)[0]["role"], "Enlisted Reserve Corps intake")
            self.assertIn("does not date activation", roles(row)[0]["timing"])

    def test_conflicting_card_and_unassigned_leads_stay_out_of_affiliations(self):
        for row in (29, 30, 32, 38, 39, 41, 42):
            self.assertFalse(roles(row))
        self.assertEqual(ROWS[30][5], "conflicting_sources")
        self.assertIn("Louis A. Sclafani", ROWS[35][7])
        update, = (u for u, a in zip(self.bundle.person_updates, self.bundle.research_attempts, strict=True)
                   if a.key == P+"attempt-41")
        self.assertTrue(update.replace_name_variants)
        self.assertEqual(update.name_variants, ["Schlesinger, Edmond"])

    def test_schlesinger_keeps_one_immediate_role_and_distinct_earlier_activities(self):
        immediate, = (a for a in self.bundle.affiliations if a.immediate_pre_oss)
        self.assertEqual(immediate.key, "arthur-schlesinger-office-war-information")
        self.assertEqual((immediate.end_date, immediate.pre_oss_temporal_basis), ("1943-04", "explicit_immediate"))
        self.assertFalse(immediate.last_civilian_pre_service)
        earlier = roles(40)
        self.assertEqual(Counter(r["kind"] for r in earlier), Counter(government_assignment=1, student=1))
        self.assertTrue(all(not r["immediate"] and not r["last"] for r in earlier))
        claim, = (c for c in self.bundle.claims if c.key == "claim-schlesinger-immediate-owi")
        self.assertIn("joined OSS in May", claim.claim_text)
        self.assertIn(P+"memoir", {s.source_key for s in claim.sources})
