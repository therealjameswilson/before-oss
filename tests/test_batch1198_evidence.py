"""Protect qualified Army categories and unresolved name evidence on page 150."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(stage):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page150-{stage}_batch-1198_2026-12-01.json").read_text(encoding="utf-8"))


class Page150ArmyTests(unittest.TestCase):
    def test_the_literal_name_conflict_does_not_become_an_occupation(self):
        data = bundle("army")
        self.assertEqual(len(data.research_attempts), 8)
        self.assertEqual(Counter(p.research_status for p in data.person_updates), {
            "conflicting_sources": 1, "needs_identity_review": 3, "occupation_only_found": 4,
        })
        conflict, = [p for p in data.person_updates if p.identity_status == "conflicting"]
        self.assertIn("Ferard", conflict.identity_evidence)
        self.assertIn("Gvjard", conflict.identity_evidence)
        self.assertFalse(any(a.person_id == conflict.person_id for a in data.affiliations))
        self.assertEqual(len(data.affiliations), len(data.claims))
        self.assertEqual({a.role_title for a in data.affiliations}, {
            "Retail manager category", "Machinist’s apprentice category",
            "General-office clerk category", "Manager or official, not elsewhere classified",
        })
        self.assertTrue(all(a.claim_confidence == "medium" and a.publication_status == "publish_qualified"
                            and a.pre_oss_temporal_basis == "temporal_relation_uncertain"
                            and not (a.organization_key or a.employer_name_status or a.immediate_pre_oss
                                     or a.last_civilian_pre_service) for a in data.affiliations))
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1198_page150_army.csv").open(
            encoding="utf-8", newline="",
        ) as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(Counter(d["decision"] for d in decisions), {"accepted": 4, "plausible": 4})


class Page150DocumentaryTests(unittest.TestCase):
    def test_student_status_and_training_do_not_count_as_employment_or_immediate_oss(self):
        data = bundle("documentary")
        self.assertEqual(len(data.research_attempts), 5)
        self.assertEqual(Counter(p.research_status for p in data.person_updates), {
            "requires_archival_review": 2, "needs_temporal_review": 2, "needs_identity_review": 1,
        })
        self.assertEqual(Counter(a.relationship_type for a in data.affiliations), {
            "student": 1, "military_assignment": 2, "employment": 1,
        })
        student, = [a for a in data.affiliations if a.relationship_type == "student"]
        self.assertEqual((student.claim_confidence, student.end_date, student.pre_oss_temporal_basis),
                         ("high", "1941-06-07", "documented_prewar"))
        self.assertIn("candidate", student.role_title)
        schools = [a for a in data.affiliations if a.relationship_type == "military_assignment"]
        self.assertEqual({a.end_date for a in schools}, {"1942-09-12", "1942-10-16"})
        self.assertEqual({a.identity_confidence for a in schools}, {"high_confidence", "probable"})
        self.assertTrue(all(a.claim_confidence == "medium" and a.publication_status == "publish_qualified"
                            and a.pre_oss_temporal_basis == "temporal_relation_uncertain" for a in schools))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in data.affiliations))
        self.assertTrue(all(a.employer_name_status is None for a in [student, *schools]))
        photo, = [a for a in data.research_attempts if "Chamrat" in a.query_text]
        self.assertFalse(any(a.person_id == photo.person_id for a in data.affiliations))

    def test_wisconsin_appointment_is_qualified_and_shell_is_not_a_claim(self):
        data = bundle("documentary")
        teaching, = [a for a in data.affiliations if a.relationship_type == "employment"]
        self.assertEqual((teaching.organization_name_as_found, teaching.employer_name_status),
                         ("University of Wisconsin", "named"))
        self.assertEqual((teaching.identity_confidence, teaching.claim_confidence, teaching.publication_status),
                         ("probable", "medium", "publish_qualified"))
        self.assertFalse(any("Shell" in (a.organization_name_as_found or "") for a in data.affiliations))
        claim, = [c for c in data.claims if c.person_id == teaching.person_id]
        self.assertEqual([c.source_key.rsplit("-", 1)[1] for c in claim.sources if c.support_type == "supports"],
                         ["regents"])

    def test_closeout_records_individual_followups_without_namesake_claims(self):
        data = bundle("closeout")
        self.assertEqual(len(data.research_attempts), 30)
        self.assertEqual(Counter(p.research_status for p in data.person_updates), {
            "needs_identity_review": 21, "requires_archival_review": 9,
        })
        self.assertTrue(all(a.attempt_number == 1 and a.sources_reviewed >= 2
                            and a.rejection_reasons and a.next_action.startswith(("Box 242:", "Box 243:"))
                            for a in data.research_attempts))
        self.assertEqual(len({a.next_action for a in data.research_attempts}), 30)
        self.assertFalse(data.claims or data.affiliations or data.organizations)
        for marker in ("Anne Forbes", "Donald Georg", "James Alfred Ford"):
            attempt, = [a for a in data.research_attempts if marker in (a.query_text or "")]
            self.assertIn("independent", attempt.research_notes + attempt.next_action)
