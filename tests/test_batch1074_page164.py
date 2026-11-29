import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1074_page164_bundle import DECISIONS, OUTPUT, P, ROWS, build_bundle


class Page164Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_all_remaining_profiles_have_one_saved_attempt(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {34, 40, 43})
        self.assertEqual(len({row[0] for row in ROWS.values()}), 43)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, {row[0] for row in ROWS.values()})
        self.assertEqual(len(self.bundle.research_attempts), 43)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_candidate_acceptance_does_not_transfer_the_role(self):
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            decisions = list(csv.DictReader(handle))
        self.assertEqual(Counter(d["decision"] for d in decisions), {"accepted": 16, "plausible": 1, "conflicting": 1})
        withheld = {ROWS[n][0] for n in (1, 2, 10, 14, 23, 25, 26, 27, 37, 39, 42, 44)}
        self.assertTrue(withheld.isdisjoint(a.person_id for a in self.bundle.affiliations))
        casualty = next(c for c in self.bundle.claims if c.key == P + "gavreledes-identity")
        self.assertEqual(casualty.person_id, ROWS[2][0])
        self.assertEqual(casualty.claim_type, "identity")

    def test_timing_and_relationships_do_not_invent_employers(self):
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))
        employment = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertEqual({a.person_id for a in employment}, {ROWS[12][0], ROWS[19][0]})
        self.assertTrue(all(a.employer_name_status == "unnamed" and not a.organization_key for a in employment))
        student = next(a for a in self.bundle.affiliations if a.key == P + "gebetsberger-school")
        self.assertEqual(student.relationship_type, "student")
        self.assertFalse(any("Sun Oil" in (a.organization_name_as_found or "") for a in self.bundle.affiliations))
        self.assertTrue(all(any(r.support_type == "supports" for r in c.sources) for c in self.bundle.claims))
