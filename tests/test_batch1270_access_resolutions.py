import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1270_access_resolutions import CREAVEN, HOOVER, NSA, OUT, WALKER


class AccessResolutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_creaven_uses_only_the_accessible_army_record_for_service_claim(self):
        f, = (f for f in self.bundle.affiliations if f.person_id==CREAVEN)
        c, = (c for c in self.bundle.claims if c.person_id==CREAVEN)
        status, = (p for p in self.bundle.person_updates if p.person_id==CREAVEN)
        self.assertEqual("military_assignment",f.relationship_type)
        self.assertEqual("1941-02-17",f.start_date)
        self.assertEqual("requires_archival_review",status.research_status)
        self.assertEqual("confirmed",status.identity_status)
        self.assertFalse(f.immediate_pre_oss)
        self.assertFalse(f.last_civilian_pre_service)
        self.assertIn("does not establish the first enlistment",c.temporal_assessment)
        hoover, = (d for d in self.bundle.sources if d.stable_url == HOOVER)
        self.assertNotIn(hoover.key,{s.source_key for s in c.sources})
        self.assertIn("Hoover item 69085.159",status.next_action)
        self.assertIn("Reading-room-only",hoover.rights_notes)

    def test_walker_distinguishes_last_reported_civilian_job_fellowship_and_army_staff_work(self):
        roles = {r.role_title:r for r in self.bundle.affiliations if r.person_id==WALKER}
        self.assertEqual(len(roles),4)
        self.assertEqual({"Government teacher","Assistant professor"},
                         {r.role_title for r in roles.values() if r.relationship_type=="employment"})
        self.assertEqual("professional_affiliation",roles["Research fellow"].relationship_type)
        self.assertEqual("military_assignment",roles["Military intelligence staff officer"].relationship_type)
        self.assertEqual(["Assistant professor"],[r.role_title for r in roles.values() if r.last_civilian_pre_service])
        self.assertFalse(any(r.immediate_pre_oss for r in roles.values()))
        self.assertTrue(all(r.claim_confidence=="high" for r in roles.values()))
        c, = (c for c in self.bundle.claims if c.affiliation_key==roles["Assistant professor"].key)
        citations = {d.key:d.stable_url for d in self.bundle.sources}
        self.assertEqual([NSA+"#page=4"],[citations[s.source_key] for s in c.sources if s.support_type=="supports"])
        self.assertIn(NSA+"#page=14",[citations[s.source_key] for s in c.sources if s.support_type=="context_only"])

    def test_source_access_followups_do_not_mark_original_jackets_reviewed(self):
        self.assertEqual(2,len(self.bundle.research_attempts))
        self.assertEqual(2,len(self.bundle.person_updates))
        self.assertEqual(5,len(self.bundle.claims))
        self.assertEqual({CREAVEN:4,WALKER:2},{a.person_id:a.attempt_number for a in self.bundle.research_attempts})
        self.assertTrue(all(a.outcome=="source_reviewed" for a in self.bundle.research_attempts))
        self.assertTrue(all(u.personnel_file_reviewed is None for u in self.bundle.person_updates))
