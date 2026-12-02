import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1280_box541_recheck import ARMY_ID, CASES, EXACT, OCS_ID, OUT, RUDOLF


class Box541RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts = {
            (int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[1])): a
            for a in cls.bundle.research_attempts
        }
        cls.updates = {u.person_id: u for u in cls.bundle.person_updates}

    def test_only_the_nineteen_flagged_people_receive_new_logs(self):
        self.assertEqual(CASES.keys() | EXACT.keys() | {RUDOLF}, self.attempts.keys())
        self.assertEqual(19, len(self.updates))
        for a in self.attempts.values():
            u = self.updates[a.person_id]
            self.assertEqual(2, a.attempt_number)
            self.assertIn("Box 541", u.next_action)
            self.assertIsNone(u.personnel_file_reviewed)
            self.assertIsNone(u.name_variants)
        self.assertIn("230/86/37/02", self.attempts[331,39].next_action)

    def test_printed_prefix_and_numeric_matches_are_only_coded_categories(self):
        for k, (_, _, _, _, img, _, kind, _) in EXACT.items():
            pid = self.attempts[k].person_id
            a, = [a for a in self.bundle.affiliations if a.person_id == pid]
            c, = [c for c in self.bundle.claims if c.person_id == pid]
            self.assertEqual(kind, a.relationship_type)
            self.assertIsNone(a.organization_name_as_found)
            self.assertIsNone(a.organization_key)
            self.assertEqual("medium", a.claim_confidence)
            self.assertEqual("publish_qualified", a.publication_status)
            self.assertIn(f"b1280-p{k[0]}-code-{img}", {s.source_key for s in c.sources if s.support_type == "supports"})
        self.assertIn("printed prefixed", self.updates[self.attempts[331,44].person_id].identity_evidence)
        self.assertIn("Jr.", self.updates[self.attempts[332,3].person_id].identity_evidence)
        for k in CASES:
            self.assertNotIn(self.attempts[k].person_id, {c.person_id for c in self.bundle.claims})
        self.assertIn("disagree by one character", self.attempts[331,32].rejection_reasons)

    def test_mosler_school_and_candidate_enlistment_are_not_employers_or_handoffs(self):
        pid = self.attempts[RUDOLF].person_id
        self.assertEqual("needs_temporal_review", self.updates[pid].research_status)
        roles = [a for a in self.bundle.affiliations if a.person_id == pid]
        self.assertEqual(3, len(roles))
        self.assertEqual({ARMY_ID, OCS_ID}, {o.organization_id for o in self.bundle.organizations})
        cls, = [a for a in roles if "candidate, class" in a.role_title]
        self.assertEqual(("1942-07-30", "1942-10-22"), (cls.start_date, cls.end_date))
        self.assertEqual("temporal_relation_uncertain", cls.pre_oss_temporal_basis)
        self.assertEqual(8, len(self.bundle.claims))
        for a in self.bundle.affiliations:
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            self.assertNotEqual("employment", a.relationship_type)
