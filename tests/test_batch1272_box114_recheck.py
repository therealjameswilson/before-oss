import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1272_box114_recheck import CASES, LC, OUT, P, SMITH


class Box114ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_research_and_archive_outcomes_are_bounded_to_all_thirteen_cases(self):
        attempts = {int(a.key.rsplit("-",1)[1]):a for a in self.bundle.research_attempts}
        updates = {u.person_id:u for u in self.bundle.person_updates}
        self.assertEqual(set(CASES),set(attempts))
        self.assertEqual(13,len(updates))
        self.assertEqual(3,sum(u.research_status=="needs_identity_review" for u in updates.values()))
        self.assertEqual(10,sum(u.research_status=="requires_archival_review" for u in updates.values()))
        for r,a in attempts.items():
            u = updates[a.person_id]
            self.assertEqual("source_reviewed",a.outcome)
            self.assertEqual(2,a.attempt_number)
            self.assertEqual(CASES[r][2],u.identity_status)
            self.assertIn("Box 114:",u.next_action)
            self.assertIsNone(u.name_variants)
            self.assertIsNone(u.personnel_file_reviewed)

    def test_postwar_and_ambiguous_sources_cannot_create_a_public_claim(self):
        self.assertEqual([],self.bundle.affiliations)
        self.assertEqual([],self.bundle.claims)
        self.assertEqual([],self.bundle.organizations)
        attempts={a.key:a for a in self.bundle.research_attempts}
        cave=attempts[P+"attempt-36"]
        cebula=attempts[P+"attempt-46"]
        cavallo=attempts[P+"attempt-30"]
        self.assertIn("not an identity bridge",cave.rejection_reasons)
        self.assertIn("1894–1933 only",cebula.rejection_reasons)
        self.assertIn("January 16, 1946",cavallo.rejection_reasons)
        self.assertIn("Hartford County",cavallo.rejection_reasons)
        self.assertTrue({LC,SMITH}<={s.stable_url for s in self.bundle.sources})
