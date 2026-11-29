import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1092_page182_opening as opening


class Page182OpeningTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = json.loads(opening.OUTPUT.read_bytes())
        if raw != opening.build_bundle():
            raise AssertionError("Batch 1092 opening bundle is not reproducible")
        cls.bundle = EvidenceBundle.model_validate(raw)

    def test_stanton_brokerage_is_separate_from_directorship(self):
        roles = {a.organization_key: a for a in self.bundle.affiliations if a.person_id == opening.STANTON}
        self.assertEqual(set(roles), {"hemphill", "paramount"})
        self.assertEqual(roles["hemphill"].relationship_type, "self_employment")
        self.assertEqual(roles["paramount"].relationship_type, "professional_affiliation")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles.values()))

    def test_roger_architecture_and_air_corps_have_separate_evidence(self):
        roles = {a.organization_key: a for a in self.bundle.affiliations if a.person_id == opening.ROGER}
        self.assertEqual({k for k, a in roles.items() if a.relationship_type == "employment"}, {"river", "little"})
        self.assertEqual(roles["air"].relationship_type, "military_assignment")
        self.assertEqual(roles["air"].pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertEqual(roles["gulick"].relationship_type, "professional_affiliation")
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in roles.values()))

    def test_five_occupation_observations_and_seven_distinct_people(self):
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 7)
        army = [a for a in self.bundle.affiliations if a.key.startswith(opening.P + "army-")]
        self.assertEqual(len(army), 5)
        self.assertEqual(sum(a.relationship_type == "student" for a in army), 1)
        self.assertTrue(all(a.organization_key is None and a.claim_confidence == "medium" for a in army))
        with opening.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = {r["target_id"]: r["decision"] for r in csv.DictReader(stream)}
        self.assertEqual(decisions, {a[4]: "accepted" for a in opening.ARMY})
