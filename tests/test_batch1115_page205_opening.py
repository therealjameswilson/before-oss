"""Boundaries for the first three page 205 dispositions and their replay."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1115_page205_opening as opening


class Page205OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_replay_preserves_three_distinct_first_reviews(self):
        expected = EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8"))
        self.assertEqual(expected, self.bundle)
        self.assertEqual({opening.HERMAN, opening.PHILIP, opening.HERSTAD},
                         {row.person_id for row in self.bundle.research_attempts})
        self.assertEqual(3, len(self.bundle.research_attempts))
        self.assertTrue(all(row.attempt_number == 1 for row in self.bundle.research_attempts))

    def test_only_church_and_paid_museum_work_are_named_employers(self):
        named = [row for row in self.bundle.affiliations if row.employer_name_status == "named"]
        self.assertEqual({(opening.HERMAN, "The American Church in Berlin"),
                          (opening.PHILIP, "Museum of Zoology, University of Michigan")},
                         {(row.person_id, row.organization_name_as_found) for row in named})
        self.assertTrue(all(row.relationship_type == "employment" for row in named))
        embassy = next(row for row in self.bundle.affiliations if row.key.endswith("-embassy"))
        self.assertEqual("government_assignment", embassy.relationship_type)
        for suffix in ("pittsburgh-assistant", "bacon-scholarship"):
            row = next(row for row in self.bundle.affiliations if row.key.endswith(suffix))
            self.assertEqual("professional_affiliation", row.relationship_type)
        self.assertFalse(any(row.immediate_pre_oss or row.last_civilian_pre_service for row in self.bundle.affiliations))

    def test_herstad_match_establishes_occupation_not_an_employer_or_unit(self):
        with opening.DECISIONS.open(encoding="utf-8", newline="") as file:
            decision, = csv.DictReader(file)
        self.assertEqual((opening.HERSTAD_MATCH, "accepted"), (decision["target_id"], decision["decision"]))
        row, = (row for row in self.bundle.affiliations if row.person_id == opening.HERSTAD)
        self.assertEqual(("unknown", "temporal_relation_uncertain", "publish_qualified"),
                         (row.relationship_type, row.pre_oss_temporal_basis, row.publication_status))
        self.assertIsNone(row.organization_key)
        self.assertIsNone(row.employer_name_status)
        claim, = (claim for claim in self.bundle.claims if claim.person_id == opening.HERSTAD)
        self.assertEqual("occupation", claim.claim_type)
