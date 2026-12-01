from pathlib import Path
import csv
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class MixedArmyCollisionTests(unittest.TestCase):
    def test_matching_candidate_is_held_and_the_second_fischer_stays_distinct(self):
        path = RESEARCH / "evidence-page146-collisions_batch-1206_2026-12-01.json"
        data = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        self.assertEqual(len(data.research_attempts),3)
        self.assertEqual(len({a.person_id for a in data.research_attempts}),3)
        self.assertTrue(all(a.attempt_number==2 and a.sources_reviewed==3 for a in data.research_attempts))
        self.assertEqual([p.research_status for p in data.person_updates],
                         ["conflicting_sources","conflicting_sources","needs_identity_review"])
        self.assertFalse(data.claims or data.affiliations)
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1206_page146_collisions.csv").open(
                encoding="utf-8",newline="") as stream:
            records = list(csv.DictReader(stream))
        self.assertEqual(len({r["target_id"] for r in records}),4)
        self.assertEqual(sorted(r["decision"] for r in records),["plausible","plausible","rejected","rejected"])
