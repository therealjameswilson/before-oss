import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1271_page44_recheck import CASES, COMMENCEMENT, OBITUARY, OUT, P


class Page44FollowupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_covered_rows_have_new_outcomes_not_fabricated_matches(self):
        attempts=dict((int(a.key.rsplit("-",1)[1]),a) for a in self.bundle.research_attempts)
        updates={u.person_id:u for u in self.bundle.person_updates}
        self.assertEqual(set(CASES),set(attempts))
        self.assertEqual(8,len(updates))
        for row,attempt in attempts.items():
            self.assertEqual(2,attempt.attempt_number)
            self.assertEqual("source_reviewed",attempt.outcome)
            update=updates[attempt.person_id]
            self.assertIn(f"Box {CASES[row][1]}:",update.next_action)
            self.assertEqual("needs_identity_review" if row==22 else "requires_archival_review",
                             update.research_status)
            self.assertIsNone(update.personnel_file_reviewed)
        self.assertEqual("ambiguous",updates[attempts[22].person_id].identity_status)
        self.assertIn("printed middle initial is C",attempts[22].rejection_reasons)
        self.assertIn("index shows no suffix",attempts[25].rejection_reasons)
        self.assertIn("Bordern",attempts[38].rejection_reasons)

    def test_boote_is_a_qualified_student_not_an_employer_or_an_oss_transfer(self):
        affiliation,=self.bundle.affiliations
        claim,=self.bundle.claims
        self.assertEqual(P+"24-1",affiliation.key)
        self.assertEqual("student",affiliation.relationship_type)
        self.assertEqual("medium",affiliation.claim_confidence)
        self.assertEqual("publish_qualified",affiliation.publication_status)
        self.assertEqual("1941",affiliation.end_date)
        self.assertIsNone(affiliation.start_date)
        self.assertFalse(affiliation.immediate_pre_oss)
        self.assertFalse(affiliation.last_civilian_pre_service)
        self.assertIn("not corroborate",claim.temporal_assessment)
        cited={s.key:s.stable_url for s in self.bundle.sources}
        self.assertEqual([OBITUARY],[cited[s.source_key] for s in claim.sources if s.support_type=="supports"])
        self.assertIn(COMMENCEMENT,[cited[s.source_key] for s in claim.sources if s.support_type=="context_only"])
        school,=self.bundle.organizations
        self.assertEqual("Georgia School of Technology",school.historical_name)
        self.assertEqual("Georgia Institute of Technology",affiliation.organization_name_as_found)
