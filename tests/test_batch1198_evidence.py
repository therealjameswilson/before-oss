"""Protect qualified Army categories and unresolved name evidence on page 150."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class Page150ArmyTests(unittest.TestCase):
    def test_the_literal_name_conflict_does_not_become_an_occupation(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page150-army_batch-1198_2026-12-01.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data.research_attempts), 8)
        self.assertEqual(Counter(p.research_status for p in data.person_updates), {
            "conflicting_sources": 1, "needs_identity_review": 3, "occupation_only_found": 4,
        })
        conflict, = [p for p in data.person_updates if p.identity_status == "conflicting"]
        self.assertIn("Ferard", conflict.identity_evidence)
        self.assertIn("Gvjard", conflict.identity_evidence)
        self.assertFalse(any(a.person_id == conflict.person_id for a in data.affiliations))
        self.assertEqual(len(data.affiliations), len(data.claims))
        self.assertEqual({a.role_title for a in data.affiliations}, {
            "Retail manager category", "Machinist’s apprentice category",
            "General-office clerk category", "Manager or official, not elsewhere classified",
        })
        self.assertTrue(all(a.claim_confidence == "medium" and a.publication_status == "publish_qualified"
                            and a.pre_oss_temporal_basis == "temporal_relation_uncertain"
                            and not (a.organization_key or a.employer_name_status or a.immediate_pre_oss
                                     or a.last_civilian_pre_service) for a in data.affiliations))
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1198_page150_army.csv").open(
            encoding="utf-8", newline="",
        ) as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(Counter(d["decision"] for d in decisions), {"accepted": 4, "plausible": 4})
