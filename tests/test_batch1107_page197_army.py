"""Check the Army-entry evidence and the separate Hasenei work pathways."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1107_page197_army as reviewed


class Page197ArmyTests(unittest.TestCase):
    def setUp(self):
        payload, self.decisions = reviewed.build()
        self.bundle = EvidenceBundle.model_validate(payload)

    def test_fixtures_and_first_attempts(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(reviewed.OUTPUT.read_text(encoding="utf-8")))
        with reviewed.DECISIONS.open(encoding="utf-8", newline="") as handle:
            self.assertEqual([(d["target_id"], d["decision"], d["rationale"]) for d in csv.DictReader(handle)], self.decisions)
        self.assertEqual(len(self.bundle.person_updates), 15)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1}), 15)
        self.assertEqual(len({i for i, _, _ in self.decisions}), 12)

    def test_named_employer_and_immediate_army_assignment_are_not_conflated(self):
        civilian, military = [a for a in self.bundle.affiliations if a.person_id == reviewed.HASENEI]
        self.assertEqual((civilian.start_date, civilian.end_date), ("1936-02", "1944-06"))
        self.assertEqual(civilian.organization_name_as_found, "Service Offset Printing Co.")
        self.assertTrue(civilian.last_civilian_pre_service)
        self.assertFalse(civilian.immediate_pre_oss)
        self.assertTrue(military.immediate_pre_oss)
        self.assertEqual(military.relationship_type, "military_assignment")
        self.assertIsNone(military.employer_name_status)
        self.assertIsNone(military.end_date)
        self.assertTrue(all(c.sources and c.claim_confidence == "confirmed"
                            for c in self.bundle.claims if c.person_id == reviewed.HASENEI))

    def test_occupation_codes_and_variant_cases_do_not_supply_employers(self):
        others = [a for a in self.bundle.affiliations if a.person_id != reviewed.HASENEI]
        self.assertEqual(len(others), 6)
        self.assertEqual(sum(a.publication_status == "publish_qualified" for a in others), 4)
        self.assertTrue(all(a.relationship_type == "unknown" and not a.organization_key for a in others))
        holds = [p for p in self.bundle.person_updates if p.research_status == "needs_identity_review"]
        self.assertEqual(len(holds), 2)
        self.assertTrue(all(c.publication_status == "withheld_low_confidence"
                            for c in self.bundle.claims if c.person_id in {p.person_id for p in holds}))
