import csv
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1155_page245_army import CASES, DECISIONS, OUT


class Page245ArmyTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.attempts = {int(a.key.rsplit("-", 1)[-1]): a for a in self.bundle.research_attempts}
        self.updates = {u.person_id: u for u in self.bundle.person_updates}

    def test_no_disputed_candidate_becomes_a_published_clue(self):
        self.assertEqual(set(CASES), set(self.attempts))
        self.assertEqual(18, len(self.updates))
        self.assertEqual({"needs_identity_review": 17, "conflicting_sources": 1},
                         Counter(u.research_status for u in self.updates.values()))
        self.assertFalse(self.bundle.claims or self.bundle.affiliations or self.bundle.organizations)
        with DECISIONS.open(encoding="utf-8", newline="") as handle:
            results = Counter(row["decision"] for row in csv.DictReader(handle))
        self.assertEqual({"probable": 10, "rejected": 1, "conflicting": 1}, results)

    def test_repeated_names_and_cross_page_conflict_are_kept_distinct(self):
        self.assertEqual(3, len({self.attempts[n].person_id for n in (34,35,36)}))
        self.assertIn("p. 244", self.attempts[24].research_notes)
        self.assertEqual("conflicting", self.updates[self.attempts[24].person_id].identity_status)
        self.assertIn("different reported birth year", self.attempts[43].research_notes)
        self.assertIn("six V. entries", self.attempts[42].research_notes)
