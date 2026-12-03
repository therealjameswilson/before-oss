import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1282_box543_recheck import CASES, DOCUMENTARY, EXACT, NEWS, OUT


class Box543ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {
            (int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[-1])): a
            for a in cls.bundle.research_attempts
        }
        cls.updates = {u.person_id: u for u in cls.bundle.person_updates}

    def test_all_eighteen_receive_one_case_specific_followup(self):
        self.assertEqual(CASES.keys() | DOCUMENTARY.keys() | EXACT.keys(), self.attempts.keys())
        self.assertEqual(18, len(self.updates))
        self.assertEqual(Counter(requires_archival_review=11, needs_identity_review=3,
                                 occupation_only_found=3, documented_prewar_employer_found=1),
                         Counter(u.research_status for u in self.updates.values()))
        for (page, _), a in self.attempts.items():
            self.assertEqual(6 if page == 332 else 2, a.attempt_number)
            self.assertIsNone(self.updates[a.person_id].personnel_file_reviewed)
            self.assertIn("Box 543", a.next_action)
        for k in ((332,32),(333,5)):
            self.assertIn("230/86/37/02", self.attempts[k].next_action)
        pid = self.attempts[332,31].person_id
        self.assertNotIn(pid, {a.person_id for a in self.bundle.claims})
        self.assertIsNone(self.updates[pid].allied_or_foreign_personnel)

    def test_newspaper_roles_do_not_become_a_civilian_handoff(self):
        pid = self.attempts[332,42].person_id
        records = [a for a in self.bundle.affiliations if a.person_id == pid]
        self.assertEqual(5,len(records))
        orgs = {o.key: o.organization_id for o in self.bundle.organizations}
        jobs = [a for a in records if a.relationship_type == "employment"]
        self.assertEqual(2, len(jobs))
        self.assertEqual({NEWS}, {orgs[a.organization_key] for a in jobs})
        self.assertTrue(all(a.claim_confidence == "confirmed" for a in jobs))
        self.assertEqual(3, sum(a.relationship_type == "government_assignment" for a in records))
        owi, = [a for a in records if a.organization_name_as_found == "U.S. Office of War Information"]
        self.assertEqual("temporal_relation_uncertain", owi.pre_oss_temporal_basis)
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in records))

    def test_military_and_coded_evidence_preserve_missing_employers(self):
        pid = self.attempts[333,7].person_id
        a, = [a for a in self.bundle.affiliations if a.person_id == pid]
        self.assertEqual("1942-05-25", a.start_date)
        self.assertEqual("military_assignment", a.relationship_type)
        self.assertFalse(a.immediate_pre_oss)
        self.assertIsNone(a.employer_name_status)
        for k, values in EXACT.items():
            pid = self.attempts[k].person_id
            a, = [a for a in self.bundle.affiliations if a.person_id == pid]
            self.assertEqual(values[-1], a.relationship_type)
            self.assertEqual("publish_qualified", a.publication_status)
            self.assertIsNone(a.organization_key)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
