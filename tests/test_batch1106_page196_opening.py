"""Protect the page 196 identity distinctions and student-only findings."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1106_page196_opening as opening


class Page196OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(opening.build())

    def test_four_first_attempts_and_deterministic_bundle(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len(self.bundle.person_updates), 4)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 4)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_vassar_is_education_only_with_order_but_no_calendar_date(self):
        affiliation, = self.bundle.affiliations
        self.assertEqual(affiliation.person_id, opening.HARRIET)
        self.assertEqual(affiliation.relationship_type, "student")
        self.assertEqual(affiliation.claim_confidence, "high")
        self.assertIsNone(affiliation.employer_name_status)
        self.assertFalse(affiliation.immediate_pre_oss)
        self.assertFalse(affiliation.last_civilian_pre_service)
        self.assertIsNone(affiliation.start_date)
        self.assertIsNone(affiliation.end_date)
        [published] = [claim for claim in self.bundle.claims if claim.publication_status == "published"]
        self.assertEqual(published.person_id, opening.HARRIET)
        self.assertEqual(len([s for s in published.sources if s.support_type == "supports"]), 2)

    def test_hart_records_remain_distinct_and_harstedt_grade_is_not_inferred(self):
        records = {p.person_id: p for p in self.bundle.person_updates}
        for pid in (opening.JAMES_CIVILIAN, opening.JAMES_BLANK, opening.HARSTEDT):
            self.assertEqual(records[pid].research_status, "needs_identity_review")
            self.assertIsNone(records[pid].personnel_category)
            self.assertIsNone(records[pid].commissioned_officer)
            self.assertIsNone(records[pid].possible_duplicate_group)
            claim, = [item for item in self.bundle.claims if item.person_id == pid]
            self.assertEqual(claim.publication_status, "withheld_low_confidence")
