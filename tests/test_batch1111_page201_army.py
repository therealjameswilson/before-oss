"""Regression checks for p. 201 civilian groups and cross-spelling evidence."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1111_page201_army as army


class Page201ArmyTests(unittest.TestCase):
    def test_checkpoint_reproduces_and_keeps_candidate_decisions_separate(self):
        raw, decisions = army.build()
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(army.OUTPUT.read_text(encoding="utf-8")))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)])
        self.assertEqual(8, len({cid for cid, _, _ in decisions}))
        self.assertEqual(12, len({a.person_id for a in bundle.research_attempts if a.attempt_number == 1}))
        self.assertEqual("conflicting", next(c.publication_status for c in bundle.claims if c.key.endswith("hold-33")))
        self.assertEqual("accepted", next(verdict for cid, verdict, _ in decisions if cid == army.HUBER_CANDIDATE))

    def test_no_employers_inferred_from_school_or_army_groups(self):
        bundle = EvidenceBundle.model_validate(army.build()[0])
        huber = [a for a in bundle.affiliations if a.person_id == army.HUBER]
        self.assertEqual({"student", "military_assignment"}, {a.relationship_type for a in huber})
        coded = [a for a in bundle.affiliations if a.person_id != army.HUBER]
        self.assertEqual(2, len(coded))
        self.assertTrue(all((a.role_title, a.organization_key, a.pre_oss_temporal_basis)
                            == (army.TEACHER, None, "temporal_relation_uncertain") for a in coded))
        self.assertTrue(all(not a.employer_name_status and not a.immediate_pre_oss and
                            not a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertTrue(any(s.key.endswith("war") and s.publication_record_date == "1943-10" for s in bundle.sources))
