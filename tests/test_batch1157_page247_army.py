import csv
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1157_page247_army import CASES, DECISIONS, OUT


class Page247ArmyTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.people = {int(a.key.rsplit("-", 1)[1]): a.person_id for a in self.bundle.research_attempts}
        self.claims = {a.person_id: a for a in self.bundle.affiliations}

    def test_every_review_explains_scope_and_keeps_timing_separate(self):
        self.assertEqual(set(CASES), set(self.people))
        self.assertEqual(19, len({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1}))
        self.assertEqual({"medium": 7, "high": 1}, Counter(a.claim_confidence for a in self.bundle.affiliations))
        self.assertEqual(8, len(self.bundle.claims))
        for role in self.bundle.affiliations:
            self.assertIsNone(role.organization_name_as_found)
            self.assertIsNone(role.organization_key)
            self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
            if role.claim_confidence == "medium":
                self.assertEqual("publish_qualified", role.publication_status)
                self.assertEqual("temporal_relation_uncertain", role.pre_oss_temporal_basis)
        self.assertEqual("high", self.claims[self.people[39]].claim_confidence)
        self.assertEqual("student", self.claims[self.people[15]].relationship_type)
        self.assertIn("Reserve entry dated 1942-09-09", next(c.claim_text for c in self.bundle.claims if c.person_id == self.people[9]))

    def test_disagreeing_names_remain_conflicts_and_postwar_sources_are_context(self):
        updates = {u.person_id: u for u in self.bundle.person_updates}
        for number in (1, 12, 25):
            self.assertEqual("conflicting", updates[self.people[number]].identity_status)
            self.assertNotIn(self.people[number], self.claims)
        for number in (26, 33):
            self.assertNotIn(self.people[number], self.claims)
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            self.assertEqual({"accepted": 8, "conflicting": 3, "probable": 5},
                             Counter(row["decision"] for row in csv.DictReader(handle)))
