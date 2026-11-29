import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1093_page183_closing as closing
from scripts import generate_batch1093_page183_opening as opening


class Batch1093ClosingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = json.loads(closing.OUTPUT.read_bytes())
        if raw != closing.build_bundle():
            raise AssertionError("The closing evidence must be reproducible")
        cls.bundle = EvidenceBundle.model_validate(raw)

    def test_all_46_distinct_first_attempts(self):
        attempts = [a for m in (opening, closing) for a in m.build_bundle()["research_attempts"]]
        self.assertEqual({int(a["key"].rsplit("-", 1)[1]) for a in attempts}, set(range(1, 47)))
        self.assertEqual(len({a["person_id"] for a in attempts}), 46)
        self.assertTrue(all(a["attempt_number"] == 1 for a in attempts))

    def test_the_school_and_name_evidence_is_not_employment(self):
        grove = [a for a in self.bundle.affiliations if a.person_id == closing.DAVID]
        self.assertEqual({a.organization_key for a in grove}, {"harvard", "boston-latin"})
        self.assertTrue(all(a.relationship_type == "student" for a in grove))
        self.assertEqual(next(a.end_date for a in grove if a.organization_key == "harvard"), "1940")
        grones, = [a for a in self.bundle.affiliations if a.person_id == closing.GRONES]
        self.assertEqual(grones.relationship_type, "military_assignment")
        self.assertEqual(grones.pre_oss_temporal_basis, "temporal_relation_uncertain")
        grobin, = [a for a in self.bundle.affiliations if a.person_id == closing.GROBIN]
        self.assertIn("co-author", grobin.role_title)
        self.assertIsNone(grobin.organization_key)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in [*grove, grones, grobin]))

    def test_variant_conflict_and_late_army_observation_remain_bounded(self):
        military = {a[1] for a in closing.ARMY}
        only_miner, = [a for a in self.bundle.affiliations if a.person_id in military]
        self.assertEqual(only_miner.person_id, closing.IRWIN)
        self.assertIsNone(only_miner.organization_key)
        self.assertEqual(only_miner.pre_oss_temporal_basis, "temporal_relation_uncertain")
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = {r["target_id"]: r["decision"] for r in csv.DictReader(stream)}
        self.assertEqual(decisions, {a[4]: "conflicting" if a[1] == closing.GRONDIN else "accepted" for a in closing.ARMY})

    def test_wartime_identity_leads_do_not_supply_prior_affiliations(self):
        for pid in [closing.SERGE, closing.GROMNICKI]:
            self.assertFalse(any(a.person_id == pid for a in self.bundle.affiliations))
        serge, = [c for c in self.bundle.claims if c.person_id == closing.SERGE]
        self.assertEqual(serge.publication_status, "withheld_low_confidence")
