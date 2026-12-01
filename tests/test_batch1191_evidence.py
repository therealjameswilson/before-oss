"""Keep after-discovery reviews, employers, and school attendance distinct."""
from collections import Counter
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class Page281DocumentaryTests(unittest.TestCase):
    def test_council_is_an_employer_but_harvard_is_not(self):
        b = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page281-documentary_batch-1191_2026-12-01.json").read_text(encoding="utf-8")
        )
        self.assertEqual(Counter(a.attempt_number for a in b.research_attempts), {2: 2})
        council, = [o for o in b.organizations if "American Council" in o.canonical_name]
        self.assertEqual(council.parent_organization_id, "b7b7e9f6-50fa-56a8-8fad-a6eec01b7cac")
        periods = [a for a in b.affiliations if a.organization_key == council.key]
        self.assertEqual([(a.start_date, a.end_date, a.employer_name_status) for a in periods],
                         [("1935", "1940", "named"), ("1941", "1943", "named")])
        student, = [a for a in b.affiliations if a.relationship_type == "student"]
        self.assertIsNone(student.employer_name_status)
        factory, = [a for a in b.affiliations if a.role_title == "Summer factory worker"]
        self.assertEqual(factory.employer_name_status, "unnamed")
        self.assertIsNone(factory.organization_key)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in b.affiliations))
