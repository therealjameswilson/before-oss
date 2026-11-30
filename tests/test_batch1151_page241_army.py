import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1151_page241_army import DECISIONS, OBSERVATIONS, OUT, P, PEOPLE, build


class Page241ArmyTests(unittest.TestCase):
    def test_occupation_and_student_records_are_not_employers(self):
        raw, _ = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual(Counter({"high": 2, "medium": 9}), Counter(c.claim_confidence for c in bundle.claims))
        self.assertEqual(3, sum(a.relationship_type == "student" for a in bundle.affiliations))
        self.assertTrue(all(a.relationship_type in {"student", "unknown"} and not (
            a.immediate_pre_oss or a.last_civilian_pre_service or a.organization_key or
            a.organization_name_as_found or a.employer_name_status or a.start_date or a.end_date
        ) for a in bundle.affiliations))
        for row, (_, code, page, _, _) in OBSERVATIONS.items():
            c = next(c for c in bundle.claims if c.key == f"{P}observation-{row}-claim")
            self.assertEqual(4, len(c.sources))
            self.assertIn(f"PDF image {page}; civilian category {code[0]}-{code[1:]}", c.sources[-1].locator_override)

    def test_ambiguous_army_rows_and_padded_probe_cannot_publish(self):
        raw, decisions = build()
        bundle = EvidenceBundle.model_validate(raw)
        pending = {PEOPLE[row][1] for row in (18, 29, 30, 44, 45)}
        self.assertFalse(any(c.person_id in pending for c in bundle.claims))
        self.assertEqual(Counter({"accepted": 13, "probable": 4}), Counter(d[1] for d in decisions))
        with DECISIONS.open(encoding="utf-8", newline="") as stream:
            actual = list(csv.DictReader(stream))
        self.assertEqual([list(d) for d in decisions], [[r["target_id"], r["decision"], r["rationale"]] for r in actual])
        self.assertEqual(16, len(bundle.research_attempts))
        self.assertEqual(["candidate_rejected"], [a.outcome for a in bundle.research_attempts if a.person_id == PEOPLE[45][1]])
        self.assertTrue({PEOPLE[4][1],PEOPLE[9][1]}.isdisjoint(a.person_id for a in bundle.research_attempts))
