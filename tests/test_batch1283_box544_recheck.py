import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1283_box544_recheck import ARMY, CASES, OUT, P, PREFIXED


class Box544DocumentaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-", 1)[-1]): a for a in cls.bundle.research_attempts}
        cls.updates = {u.person_id: u for u in cls.bundle.person_updates}

    def test_all_twenty_dispositions_have_individual_routes_and_stable_slots(self):
        self.assertEqual(ARMY.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(20, len(self.updates))
        self.assertEqual(Counter(occupation_only_found=7, needs_identity_review=8, requires_archival_review=5),
                         Counter(u.research_status for u in self.updates.values()))
        for row, a in self.attempts.items():
            self.assertEqual(2 if row <= 23 else 3, a.attempt_number)
            self.assertIsNone(self.updates[a.person_id].personnel_file_reviewed)
            self.assertIn("Box 544", a.next_action)
        self.assertIn("230/86/37/02", self.attempts[22].next_action)

    def test_categories_publish_qualified_but_are_never_employers(self):
        self.assertEqual(7, len(self.bundle.claims))
        self.assertEqual(7, len(self.bundle.affiliations))
        self.assertFalse(self.bundle.organizations)
        for row, (_, _, _, _, img, _, _, kind, _, _) in ARMY.items():
            pid = self.attempts[row].person_id
            a, = [a for a in self.bundle.affiliations if a.person_id == pid]
            c, = [c for c in self.bundle.claims if c.person_id == pid]
            self.assertIsNone(a.organization_name_as_found)
            self.assertIsNone(a.organization_key)
            self.assertEqual(kind, a.relationship_type)
            self.assertEqual("medium", a.claim_confidence)
            self.assertEqual("publish_qualified", a.publication_status)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            self.assertIn(P + f"code-{img}", {s.source_key for s in c.sources if s.support_type == "supports"})
        pref = self.updates[self.attempts[PREFIXED].person_id]
        self.assertIn("printed letter-prefixed", pref.identity_evidence)
        self.assertIn("teacher or instructor", next(c.claim_text for c in self.bundle.claims if c.person_id == pref.person_id))

    def test_only_two_cards_are_dated_before_oss_and_officers_remain_unlinked(self):
        by_person = {a.person_id: row for row, a in self.attempts.items()}
        self.assertEqual({16, 21}, {by_person[a.person_id] for a in self.bundle.affiliations
                                    if a.pre_oss_temporal_basis == "documented_prewar"})
        self.assertIn("different Army record", self.updates[self.attempts[16].person_id].identity_evidence)
        for row in (11,19,24,29):
            pid = self.attempts[row].person_id
            self.assertEqual("ambiguous", self.updates[pid].identity_status)
            self.assertNotIn(pid, {c.person_id for c in self.bundle.claims})
