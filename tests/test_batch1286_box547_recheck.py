from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1286_box547_recheck import ARMY_ID, CARDS, CASES, OUT


class Box547ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {(int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[-1])): a
                        for a in cls.bundle.research_attempts}
        cls.people = {u.person_id: u for u in cls.bundle.person_updates}

    def pid(self, row, page=335):
        return self.attempts[page,row].person_id

    def test_second_review_preserves_identity_limits(self):
        self.assertEqual({(335, r) for r in CARDS} | CASES.keys(), self.attempts.keys())
        self.assertEqual(Counter(occupation_only_found=7, needs_identity_review=5,
                                 requires_archival_review=5, needs_temporal_review=2),
                         Counter(p.research_status for p in self.people.values()))
        for a in self.attempts.values():
            self.assertEqual(2, a.attempt_number)
            self.assertIn("Box 547", a.next_action)
            self.assertIsNone(self.people[a.person_id].personnel_file_reviewed)
        self.assertEqual(["Joseph E Murphy"], self.people[self.pid(12)].name_variants)
        self.assertEqual(["James W Murray Jr"], self.people[self.pid(26)].name_variants)
        for row in (32, 35, 36):
            self.assertEqual("ambiguous", self.people[self.pid(row)].identity_status)
        self.assertIn("Muurphy", self.people[self.pid(7,336)].identity_evidence)
        self.assertIn("possibly", self.people[self.pid(36)].identity_evidence)

    def test_dated_army_enlistments_not_inferred_transfers(self):
        rows = {a.person_id: a for a in self.bundle.affiliations if a.relationship_type == "military_assignment"}
        self.assertEqual({self.pid(27),self.pid(34)}, rows.keys())
        self.assertEqual("1942-05-16", rows[self.pid(27)].start_date)
        self.assertEqual("1940-07-24", rows[self.pid(34)].start_date)
        self.assertEqual({ARMY_ID}, {o.organization_id for o in self.bundle.organizations})
        for a in rows.values():
            self.assertEqual("documented_prewar", a.pre_oss_temporal_basis)
            self.assertEqual("high", a.claim_confidence)
            self.assertIsNone(a.end_date)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)

    def test_occupation_and_student_status_are_not_employment(self):
        roles = {a.person_id: a for a in self.bundle.affiliations if a.relationship_type != "military_assignment"}
        self.assertEqual(8, len(roles))
        self.assertEqual({self.pid(12),self.pid(23)}, {p for p,a in roles.items() if a.relationship_type == "student"})
        self.assertEqual({self.pid(13),self.pid(16)}, {p for p,a in roles.items() if "reserve record" in a.research_notes})
        self.assertEqual({self.pid(27)}, {p for p,a in roles.items() if a.pre_oss_temporal_basis == "documented_prewar"})
        self.assertTrue(all(a.publication_status == "publish_qualified" and a.organization_key is None
                            and a.organization_name_as_found is None and not a.last_civilian_pre_service
                            for a in roles.values()))
        self.assertNotIn(self.pid(33), roles)
        self.assertNotIn(self.pid(34), roles)
