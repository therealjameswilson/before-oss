"""Exercise first-review accounting and the final page 202 provenance gates."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import (
    generate_batch1112_page202_army as army,
    generate_batch1112_page202_careers as careers,
    generate_batch1112_page202_closing as closing,
    generate_batch1112_page202_opening as opening,
)


class Page202ClosingTests(unittest.TestCase):
    def test_all_43_new_first_reviews_are_distinct_and_replay(self):
        saved = EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8"))
        self.assertEqual(saved, EvidenceBundle.model_validate(closing.build()))
        batches = (opening.build(), army.build()[0], careers.build(), closing.build())
        ids = [r["person_id"] for bundle in batches for r in bundle["research_attempts"] if r["attempt_number"] == 1]
        self.assertEqual((43, 43), (len(ids), len(set(ids))))

    def test_dated_engineering_job_does_not_fix_ministry_or_recruitment_sequence(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        jobs = [a for a in bundle.affiliations if a.person_id == closing.HEKKING]
        self.assertEqual(2, len(jobs))
        state, ministry = jobs
        self.assertEqual(("employment", "named", "high", "documented_prewar"),
                         (state.relationship_type, state.employer_name_status, state.claim_confidence, state.pre_oss_temporal_basis))
        self.assertEqual(("government_assignment", "medium", "temporal_relation_uncertain"),
                         (ministry.relationship_type, ministry.claim_confidence, ministry.pre_oss_temporal_basis))
        self.assertTrue(all(not a.last_civilian_pre_service and not a.immediate_pre_oss for a in jobs))

    def test_student_is_distinct_from_service_and_navy_match_is_identity_only(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        earlier, = [a for a in bundle.affiliations if a.person_id == closing.HELDE]
        self.assertEqual("student", earlier.relationship_type)
        self.assertFalse(any(a.person_id == closing.HELLER for a in bundle.affiliations))
        match, = [c for c in bundle.claims if c.person_id == closing.HELLER]
        self.assertEqual(("identity", "published", None), (match.claim_type, match.publication_status, match.affiliation_key))

    def test_uncorroborated_namesakes_never_become_affiliations(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        for row in (10, 11, 16, 18, 25, 26, 38, 40):
            with self.subTest(row=row):
                claim = next(c for c in bundle.claims if c.key == closing.P+f"hold-{row}")
                self.assertEqual("withheld_low_confidence", claim.publication_status)
                self.assertIsNone(claim.affiliation_key)
