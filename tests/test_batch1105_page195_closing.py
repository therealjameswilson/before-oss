"""Guard the page 195 dispositions and the limits of the officer comparisons."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1105_page195_closing as closing


class Page195ClosingTests(unittest.TestCase):
    def test_28_first_reviews_have_distinct_ids_and_reproducible_evidence(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len(bundle.person_updates), 28)
        self.assertEqual(len({a.person_id for a in bundle.research_attempts}), 28)
        self.assertTrue(all(a.attempt_number == 1 for a in bundle.research_attempts))

    def test_no_namesake_or_missing_role_is_published_as_an_affiliation(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        self.assertEqual(bundle.affiliations, [])
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" for c in bundle.claims))
        self.assertTrue(all(p.research_status in {"needs_identity_review", "requires_archival_review"} for p in bundle.person_updates))
        self.assertTrue(all(p.personnel_category is None and p.commissioned_officer is None for p in bundle.person_updates))

    def test_actual_order_header_and_two_officer_nonmatches(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        source = next(s for s in bundle.sources if s.key.endswith("-orders"))
        self.assertIn("69th Infantry Division", source.title)
        self.assertEqual(source.publication_record_date, "1945-03-23")
        for row in (25, 27):
            match = next(a for a in bundle.research_attempts if a.key.endswith(f"-attempt-{row}"))
            self.assertEqual(match.candidate_sources_rejected, 1)
            self.assertIn("different protected", match.rejection_reasons or "")
