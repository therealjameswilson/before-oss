import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1089_opening_bundle as opening


class Page179OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = opening.build_bundle()
        self.assertEqual(raw, json.loads(opening.OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_attempts_and_protected_matches_are_unique(self):
        self.assertEqual(len(self.bundle.research_attempts), 11)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 11)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        with opening.DECISIONS.open(newline="", encoding="utf-8") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len(decisions), 8)
        self.assertEqual({d["target_id"] for d in decisions}, {r[4] for r in opening.ARMY})

    def test_military_branch_and_earlier_guard_service_are_distinct(self):
        rows = [a for a in self.bundle.affiliations if a.person_id == opening.GREASER]
        self.assertEqual({a.organization_key for a in rows}, {"guard-org", "army-org"})
        (prior,) = [a for a in rows if a.immediate_pre_oss]
        self.assertEqual(prior.organization_key, "army-org")
        self.assertEqual(prior.pre_oss_temporal_basis, "strongly_date_bounded")
        self.assertFalse(any(a.last_civilian_pre_service for a in rows))

    def test_civilian_consulting_is_not_an_assumed_employer(self):
        rows = [a for a in self.bundle.affiliations if a.person_id == opening.GREEN]
        (prior,) = [a for a in rows if a.immediate_pre_oss]
        self.assertEqual(prior.pre_oss_temporal_basis, "explicit_immediate")
        self.assertEqual(prior.relationship_type, "military_assignment")
        (civilian,) = [a for a in rows if a.role_title == "industrial relations consultant"]
        self.assertIsNone(civilian.organization_key)
        self.assertEqual(civilian.relationship_type, "unknown")

    def test_ambiguous_chronology_does_not_feed_verified_employer_results(self):
        rows = [a for a in self.bundle.affiliations if a.person_id == opening.GRAZE]
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(a.publication_status == "publish_qualified" and a.identity_confidence == "probable" for a in rows))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in rows))
        self.assertFalse(any(a.person_id == opening.ARMY[0][1] for a in self.bundle.affiliations))
