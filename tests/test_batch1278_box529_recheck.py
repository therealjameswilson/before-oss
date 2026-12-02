import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1278_box529_recheck import CASES, COI_ID, EXACT, OUT


class Box529RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts={(int(a.key.split("-")[1][1:]),int(a.key.rsplit("-",1)[1])):a
                      for a in cls.bundle.research_attempts}
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def test_all_five_flagged_rows_and_eight_additional_reviews(self):
        self.assertEqual(CASES.keys()|EXACT.keys()|{(323,41),(324,2)},self.attempts.keys())
        self.assertEqual(13,len(self.updates))
        for key in CASES:
            a=self.attempts[key]
            u=self.updates[a.person_id]
            self.assertEqual(2,a.attempt_number)
            self.assertEqual("requires_archival_review",u.research_status)
            self.assertIn("Box 529",u.next_action)
            self.assertIsNone(u.personnel_file_reviewed)
            self.assertNotIn(u.person_id,{c.person_id for c in self.bundle.claims})

    def test_neumann_allied_assignments_keep_exact_day_conflict(self):
        pid=self.attempts[323,41].person_id
        u=self.updates[pid]
        self.assertTrue(u.commissioned_officer and u.allied_or_foreign_personnel)
        self.assertEqual("foreign_or_allied_military_personnel",u.personnel_category)
        roles=[a for a in self.bundle.affiliations if a.person_id==pid]
        self.assertEqual(4,len(roles))
        self.assertTrue(all(a.relationship_type=="military_assignment" and
                            not a.immediate_pre_oss and not a.last_civilian_pre_service for a in roles))
        agde,=[a for a in roles if a.start_date=="1940-06"]
        self.assertIn("June 13 and 14",agde.date_precision)
        self.assertIn("Exact day omitted",agde.research_notes)

    def test_missal_predecessor_is_not_civilian_employment(self):
        pid=self.attempts[324,2].person_id
        role,=[a for a in self.bundle.affiliations if a.person_id==pid]
        self.assertEqual("government_assignment",role.relationship_type)
        self.assertEqual("strongly_date_bounded",role.pre_oss_temporal_basis)
        self.assertEqual("1942-05",role.start_date)
        self.assertTrue(role.immediate_pre_oss)
        self.assertFalse(role.last_civilian_pre_service)
        self.assertEqual(COI_ID,next(o.organization_id for o in self.bundle.organizations if o.key==role.organization_key))

    def test_army_categories_do_not_create_employers_or_immediacy(self):
        for k,(_,prior,_,_,_,page,_,_,kind) in EXACT.items():
            attempt=self.attempts[k]
            self.assertEqual(prior+1,attempt.attempt_number)
            role,=[a for a in self.bundle.affiliations if a.person_id==attempt.person_id]
            self.assertEqual(kind,role.relationship_type)
            self.assertEqual("publish_qualified",role.publication_status)
            self.assertEqual("medium",role.claim_confidence)
            self.assertEqual("temporal_relation_uncertain",role.pre_oss_temporal_basis)
            self.assertIsNone(role.organization_name_as_found)
            self.assertIsNone(role.organization_key)
            self.assertFalse(role.immediate_pre_oss)
            claim,=[c for c in self.bundle.claims if c.person_id==attempt.person_id]
            self.assertIn(f"b1278-p{k[0]}-code-{page}",{s.source_key for s in claim.sources if s.support_type=="supports"})
