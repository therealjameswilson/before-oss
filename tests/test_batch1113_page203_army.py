"""Test the Batch 1113 Army checkpoint and protect source and time boundaries."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1113_page203_army as army


class Page203ArmyTests(unittest.TestCase):
    def setUp(self):
        bundle, self.decisions = army.build()
        self.bundle = EvidenceBundle.model_validate(bundle)

    def test_review_export_replays_exactly(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(army.OUTPUT.read_text(encoding="utf-8")))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(self.decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in rows])
        self.assertEqual(19, len({a.person_id for a in self.bundle.research_attempts}))
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        self.assertEqual({"accepted": 11, "probable": 4}, {d: sum(v == d for _, v, _ in self.decisions)
                                                            for d in ("accepted", "probable")})

    def test_no_occupation_is_promoted_to_named_employment(self):
        self.assertEqual(10, len(self.bundle.affiliations))
        self.assertFalse(self.bundle.organizations)
        self.assertTrue(all(a.organization_key is None and a.organization_name_as_found is None
                            and not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in self.bundle.affiliations))
        self.assertEqual(1, sum(a.relationship_type == "student" for a in self.bundle.affiliations))
        self.assertEqual(9, sum(a.publication_status == "publish_qualified"
                                and a.pre_oss_temporal_basis == "temporal_relation_uncertain"
                                for a in self.bundle.affiliations))
        self.assertEqual(["1941-03-13"], [a.start_date for a in self.bundle.affiliations
                                          if a.publication_status == "published"])

    def test_variant_and_disputed_identity_claims_link_no_affiliation(self):
        held = [c for c in self.bundle.claims if c.publication_status == "withheld_low_confidence"]
        self.assertEqual(4, len(held))
        self.assertTrue(all(c.claim_type == "identity" and c.affiliation_key is None for c in held))
        dewey = [p for p in self.bundle.person_updates if p.possible_duplicate_group == army.DEWEY_GROUP]
        self.assertEqual(2, len({p.person_id for p in dewey}))
        self.assertTrue(all(p.identity_status == "ambiguous" for p in dewey))
