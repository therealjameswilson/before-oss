import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1274_page76_recheck import CASES, IDENTITY_REVIEW, OUT


class Page76RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts={int(a.key.rsplit("-",1)[1]):a for a in cls.bundle.research_attempts}
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def test_all_page_76_cases_get_individual_source_outcomes(self):
        self.assertEqual(CASES.keys(),self.attempts.keys())
        self.assertEqual(26,len(self.bundle.research_attempts))
        self.assertEqual(26,len(self.updates))
        for row,a in self.attempts.items():
            u=self.updates[a.person_id]
            self.assertEqual(2,a.attempt_number)
            self.assertEqual("source_reviewed",a.outcome)
            self.assertEqual("needs_identity_review" if row in IDENTITY_REVIEW else "requires_archival_review",
                             u.research_status)
            self.assertIn(f"Box {CASES[row][1]}",u.next_action)
            self.assertIsNone(u.name_variants)
            self.assertIsNone(u.personnel_file_reviewed)

    def test_hiring_and_similar_names_are_not_pre_oss_claims(self):
        self.assertEqual([],self.bundle.affiliations)
        self.assertEqual([],self.bundle.claims)
        self.assertEqual([],self.bundle.organizations)
        mary=self.updates[self.attempts[23].person_id]
        self.assertEqual("high_confidence",mary.identity_status)
        self.assertIn("Box 116, File 39",mary.next_action)
        self.assertIn("June 1944",mary.next_action)
        self.assertNotEqual(self.attempts[39].person_id,self.attempts[41].person_id)
        for row in (39,41):
            self.assertEqual("ambiguous",self.updates[self.attempts[row].person_id].identity_status)
        self.assertIn("September 1940",self.attempts[46].rejection_reasons)
