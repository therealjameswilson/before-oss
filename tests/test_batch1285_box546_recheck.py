from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1285_box546_recheck import CASES, EXACT, OUT, HARVARD, DARTMOUTH, TRAIN


class Box546ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {
            (int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[-1])): a
            for a in cls.bundle.research_attempts
        }
        cls.updates = {u.person_id: u for u in cls.bundle.person_updates}

    def test_dispositions_and_archival_route(self):
        self.assertEqual(CASES.keys() | EXACT.keys(), self.attempts.keys())
        self.assertEqual(24, len(self.updates))
        self.assertEqual(Counter(occupation_only_found=2, needs_identity_review=10, requires_archival_review=12),
                         Counter(u.research_status for u in self.updates.values()))
        for attempt in self.attempts.values():
            self.assertEqual(2, attempt.attempt_number)
            self.assertIsNone(self.updates[attempt.person_id].personnel_file_reviewed)
            self.assertIn("Box 546", attempt.next_action)
        self.assertEqual({(334,41)}, {k for k, a in self.attempts.items() if "230/86/37/02" in a.next_action})

    def test_card_categories_are_qualified_and_not_employers(self):
        self.assertEqual(2, len(self.bundle.claims))
        self.assertFalse(self.bundle.organizations)
        roles = {a.person_id: a for a in self.bundle.affiliations}
        self.assertEqual({self.attempts[k].person_id for k in EXACT}, roles.keys())
        for k, card in EXACT.items():
            role = roles[self.attempts[k].person_id]
            self.assertIn(card[-1], role.role_title)
            self.assertEqual(f"Recorded {card[4]}", role.date_precision)
            self.assertIsNone(role.organization_name_as_found)
            self.assertIsNone(role.organization_key)
            self.assertEqual("unknown", role.relationship_type)
            self.assertEqual("temporal_relation_uncertain", role.pre_oss_temporal_basis)
            self.assertEqual("publish_qualified", role.publication_status)
            self.assertEqual("medium", role.claim_confidence)
            self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)

    def test_plausible_namesakes_stay_in_review(self):
        references = {str(s.stable_url) for s in self.bundle.sources}
        self.assertTrue({HARVARD, DARTMOUTH, TRAIN} <= references)
        for k in ((334,23),(334,29),(334,30),(334,35),(334,41)):
            pid = self.attempts[k].person_id
            self.assertEqual("needs_identity_review", self.updates[pid].research_status)
            self.assertEqual("ambiguous", self.updates[pid].identity_status)
            self.assertNotIn(pid, {a.person_id for a in self.bundle.affiliations})
