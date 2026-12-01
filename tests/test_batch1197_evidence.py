"""Keep documented university work and unnamed industrial employment distinct."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(stage):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page287-{stage}_batch-1197_2026-12-01.json").read_text(encoding="utf-8"))


class Page287DocumentaryTests(unittest.TestCase):
    def test_macbain_assistant_coach_is_not_the_1929_student_role(self):
        data = bundle("macbain")
        job, = [a for a in data.affiliations if a.relationship_type == "employment"]
        study, = [a for a in data.affiliations if a.relationship_type == "student"]
        self.assertEqual((job.role_title, job.employer_name_status), ("Assistant crew coach", "named"))
        self.assertIsNone(study.employer_name_status)
        self.assertEqual(study.end_date, "1929")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in data.affiliations))

    def test_maccarone_industrial_work_has_no_invented_employer(self):
        data = bundle("maccarone")
        work, = data.affiliations
        self.assertEqual(work.employer_name_status, "unnamed")
        self.assertTrue(work.last_civilian_pre_service)
        self.assertFalse(work.immediate_pre_oss)
        self.assertIsNone(work.organization_key)
        self.assertIsNone(work.organization_name_as_found)
