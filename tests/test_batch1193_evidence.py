"""Protect distinctions between cited early work, education and wartime chronology."""
from collections import Counter
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

PATH = Path(__file__).resolve().parents[1] / "research/evidence-page283-documentary_batch-1193_2026-12-01.json"


class Page283DocumentaryTests(unittest.TestCase):
    def test_three_first_reviews_with_two_distinct_employers(self):
        bundle = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        self.assertEqual(Counter(a.attempt_number for a in bundle.research_attempts), {1:3})
        self.assertEqual(Counter(a.claim_confidence for a in bundle.affiliations), {"high":5})
        named = [item for item in bundle.affiliations if item.employer_name_status == "named"]
        self.assertEqual(len({a.person_id for a in named}), 2)
        self.assertTrue(all(a.relationship_type == "employment" for a in named))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in bundle.affiliations))

    def test_chicago_parent_is_distinct_and_postwar_oil_is_not_claimed(self):
        bundle = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        institute, = [o for o in bundle.organizations if "Oriental Institute" in o.canonical_name]
        chicago, = [o for o in bundle.organizations if o.canonical_name == "University of Chicago"]
        self.assertEqual(institute.parent_organization_id, chicago.organization_id)
        self.assertFalse(any("Atlantic Refining" in o.canonical_name for o in bundle.organizations))
        earlier, = [a for a in bundle.affiliations if a.organization_key == institute.key]
        self.assertIn("not before OSS", earlier.research_notes)
