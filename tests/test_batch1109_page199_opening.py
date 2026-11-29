"""Avoid attributing neighboring OSS interview paragraphs to Floyd Haycox."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1109_page199_opening as opening


class Page199OpeningTests(unittest.TestCase):
    def test_first_review_and_published_evidence_are_reproducible(self):
        bundle = EvidenceBundle.model_validate(opening.build())
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual([r.person_id for r in bundle.research_attempts], [opening.HAYCOX])
        self.assertEqual(len(bundle.affiliations), 3)
        immediate, = [a for a in bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual((immediate.organization_name_as_found, immediate.end_date),
                         ("Vth Army Headquarters", "1944-03-22"))
        self.assertEqual({a.relationship_type for a in bundle.affiliations}, {"military_assignment", "student", "unknown"})
        self.assertTrue(all(a.employer_name_status is None and not a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertTrue(all("steel mill" not in c.claim_text and "Oran" not in c.claim_text for c in bundle.claims))
