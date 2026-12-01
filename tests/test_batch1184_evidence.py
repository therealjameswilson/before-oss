"""The shipboard work of one person cannot be assigned to a colleague."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


def evidence(kind):
    p=Path(__file__).resolve().parents[1]/"research"/f"evidence-page274-{kind}_batch-1184_2026-12-01.json"
    return EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8"))


class Page274OpeningTests(unittest.TestCase):
    def test_only_corroborated_lesout_gets_the_qualified_report(self):
        bundle=evidence("lesout")
        assessment={u.research_status:u for u in bundle.person_updates}
        self.assertEqual(set(assessment),{"needs_identity_review","needs_temporal_review"})
        role,=bundle.affiliations
        self.assertEqual(role.person_id,assessment["needs_temporal_review"].person_id)
        self.assertNotEqual(role.person_id,assessment["needs_identity_review"].person_id)
        self.assertIsNone(role.start_date)
        self.assertIsNone(role.end_date)
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        self.assertEqual((role.claim_confidence,role.publication_status),("medium","publish_qualified"))
        self.assertNotIn("cook",role.role_title.lower())
        self.assertEqual(len(bundle.research_attempts),2)

    def test_page_saves_45_new_individual_outcomes_without_replacing_jane_lester(self):
        opening=evidence("lesout")
        close=evidence("closeout")
        attempts=opening.research_attempts+close.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}),45)
        self.assertEqual(len(attempts),45)
        self.assertTrue(all(a.attempt_number==1 for a in attempts))
        self.assertFalse(any(a.key.endswith("-attempt-20") for a in close.research_attempts))

    def test_castille_affiliation_is_not_payroll_or_a_confirmed_transfer(self):
        b=evidence("closeout")
        role,=b.affiliations
        self.assertEqual((role.identity_confidence,role.claim_confidence),("probable","medium"))
        self.assertEqual(role.relationship_type,"professional_affiliation")
        self.assertIsNone(role.employer_name_status)
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        for row in (31,32,34,35,36,46):
            a,=[a for a in b.research_attempts if a.key.endswith(f"-attempt-{row}")]
            self.assertNotEqual(a.person_id,role.person_id)
            self.assertFalse(any(c.person_id==a.person_id for c in b.claims))
