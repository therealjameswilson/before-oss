"""Protect page 206 earlier-role and identity boundaries on replay."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1116_page206_opening as opening


class Page206OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_replays_two_distinct_first_reviews_and_one_protected_comparison(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({(opening.HEWES, 1), (opening.HEURICH, 1)},
                         {(row.person_id, row.attempt_number) for row in self.bundle.research_attempts})
        with opening.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decision, = csv.DictReader(stream)
        self.assertEqual((opening.MATCH, "accepted"), (decision["target_id"], decision["decision"]))

    def test_academic_work_and_wartime_mapping_are_not_named_jobs(self):
        self.assertEqual({opening.HEWES}, {a.person_id for a in self.bundle.affiliations})
        self.assertEqual({("professional_affiliation", "documented_prewar", "published"),
                          ("government_assignment", "temporal_relation_uncertain", "publish_qualified")},
                         {(a.relationship_type, a.pre_oss_temporal_basis, a.publication_status) for a in self.bundle.affiliations})
        self.assertTrue(all(not (a.employer_name_status or a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in self.bundle.affiliations))

    def test_heurich_order_is_identity_context_only(self):
        row, = (c for c in self.bundle.claims if c.person_id == opening.HEURICH)
        self.assertEqual(("identity", None, "publish_qualified"),
                         (row.claim_type, row.affiliation_key, row.publication_status))
