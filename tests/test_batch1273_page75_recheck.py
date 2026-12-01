import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1273_page75_recheck import CASES, OUT, P


class Page75RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_batch_covers_all_twenty_four_people_in_three_boxes(self):
        by_row={int(a.key.rsplit("-",1)[1]):a for a in self.bundle.research_attempts}
        by_person={u.person_id:u for u in self.bundle.person_updates}
        self.assertEqual(set(CASES),set(by_row))
        self.assertEqual(24,len(by_person))
        self.assertEqual(7,sum(u.research_status=="needs_identity_review" for u in by_person.values()))
        self.assertEqual(16,sum(u.research_status=="requires_archival_review" for u in by_person.values()))
        for row,a in by_row.items():
            u=by_person[a.person_id]
            self.assertEqual(2,a.attempt_number)
            self.assertEqual("source_reviewed",a.outcome)
            self.assertEqual(CASES[row][2],u.research_status)
            self.assertIn(f"Box {CASES[row][1]}",u.next_action)
            self.assertIsNone(u.name_variants)
            self.assertIsNone(u.personnel_file_reviewed)
        self.assertIn("byte-for-byte duplicates",by_row[11].rejection_reasons)
        self.assertIn("roll 17",by_row[33].next_action)

    def test_only_cerretas_student_category_is_published_with_limits(self):
        affiliation,=self.bundle.affiliations
        claim,=self.bundle.claims
        self.assertEqual(P+"16-1",affiliation.key)
        self.assertEqual("student",affiliation.relationship_type)
        self.assertEqual("medium",affiliation.claim_confidence)
        self.assertEqual("publish_qualified",affiliation.publication_status)
        self.assertEqual("temporal_relation_uncertain",affiliation.pre_oss_temporal_basis)
        self.assertIsNone(affiliation.organization_key)
        self.assertIsNone(affiliation.organization_name_as_found)
        self.assertFalse(affiliation.immediate_pre_oss)
        self.assertFalse(affiliation.last_civilian_pre_service)
        self.assertEqual({P+"army",P+"codes"},{s.source_key for s in claim.sources if s.support_type=="supports"})
        self.assertEqual([],self.bundle.organizations)
