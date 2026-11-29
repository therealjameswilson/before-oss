import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1068_opening_bundle import PERSON as SHUJI
from scripts.generate_batch1068_page158_bundle import ARMY, OUTPUT, ROOT, ROWS, build_bundle


class Batch1068Page158Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def facts(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == ROWS[row][0]]

    def test_roster_has_one_first_attempt_per_remaining_entry(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {4})
        ids = {pid for pid, _, _ in ROWS.values()}
        self.assertEqual(len(ids), 45)
        self.assertEqual(ids, {u.person_id for u in self.bundle.person_updates})
        self.assertEqual(ids, {a.person_id for a in self.bundle.research_attempts})
        self.assertNotIn(SHUJI, ids)

    def test_army_decisions_and_public_guardrails(self):
        path = ROOT / "research/army_review_decisions_2026-11-29_batch1068.csv"
        with path.open(newline="", encoding="utf-8") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len(decisions), 15)
        self.assertEqual(len({d["target_id"] for d in decisions}), 15)
        self.assertEqual(sum(d["decision"] == "accepted" for d in decisions), len(ARMY))
        for row in ARMY:
            (observation,) = self.facts(row)
            self.assertIsNone(observation.organization_key)
            self.assertEqual(observation.publication_status, "publish_qualified")
            self.assertFalse(observation.immediate_pre_oss or observation.last_civilian_pre_service)
        for row in (1, 23, 28, 39, 42, 46):
            self.assertEqual(self.facts(row), [])
        self.assertEqual(self.facts(33)[0].relationship_type, "student")
        self.assertEqual(self.facts(36)[0].occupation, "petroleum-refining occupation")
        public_fuqua = [c for c in self.bundle.claims if c.person_id == ROWS[36][0] and c.publication_status.startswith("publish")]
        (claim,) = public_fuqua
        self.assertNotIn("Sun Oil", claim.model_dump_json())
        self.assertNotIn("Howard County Refining", claim.model_dump_json())

    def test_fultz_red_cross_and_school_are_distinct_and_not_immediate(self):
        school, red_cross, chicago = self.facts(27)
        self.assertEqual((school.organization_key, school.relationship_type), ("albanian-school", "employment"))
        self.assertEqual(red_cross.relationship_type, "professional_affiliation")
        self.assertEqual(chicago.publication_status, "publish_qualified")
        self.assertTrue(all(not (r.immediate_pre_oss or r.last_civilian_pre_service) for r in self.facts(27)))
