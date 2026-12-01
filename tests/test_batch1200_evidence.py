"""Guard against transferring work from competing Army name candidates."""
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1200_page152_army import CASES, HOLDS

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class Page152ArmyTests(unittest.TestCase):
    def test_exact_field_is_not_sufficient_for_common_names_or_variants(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page152-army_batch-1200_2026-12-01.json").read_text(encoding="utf-8"))
        attempts = {int(a.key.rsplit("-", 1)[1]): a for a in data.research_attempts}
        self.assertEqual(set(attempts), set(CASES))
        self.assertEqual(len(attempts), 12)
        self.assertTrue({attempts[row].person_id for row in HOLDS}.isdisjoint({c.person_id for c in data.claims}))
        self.assertIn("after OSS dissolution", attempts[9].rejection_reasons)
        self.assertIn("Dionisios", attempts[42].rejection_reasons)
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1200_page152_army.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({r["target_id"] for r in rows}), 12)
        self.assertEqual(sum(r["decision"] == "accepted" for r in rows), 3)
        self.assertEqual(sum(r["decision"] == "plausible" for r in rows), 9)
        self.assertEqual(len(data.affiliations), 3)
        self.assertTrue(all(not (a.organization_key or a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in data.affiliations))
        self.assertEqual([a.person_id for a in data.affiliations if a.claim_confidence == "high"], [attempts[7].person_id])
