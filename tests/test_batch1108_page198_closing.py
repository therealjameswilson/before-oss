"""Keep page 198 archival leads and Hawkins's three statuses distinct."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1108_page198_army as army
from scripts import generate_batch1108_page198_closing as closing
from scripts import generate_batch1108_page198_opening as opening


class Page198ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_reproducible_output_and_nonoverlapping_first_reviews(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        first = [{a["person_id"] for a in package["research_attempts"] if a["attempt_number"] == 1}
                 for package in (opening.build(), army.build()[0], closing.build())]
        self.assertEqual([len(cohort) for cohort in first], [3, 16, 25])
        self.assertEqual(len(set.union(*first)), 44)

    def test_hawkins_paid_government_role_not_civilian_or_military_coursework(self):
        activities = self.bundle.affiliations
        self.assertEqual({a.person_id for a in activities}, {closing.ADELAIDE})
        self.assertEqual(len(activities), 3)
        immediate, = [a for a in activities if a.immediate_pre_oss]
        self.assertEqual((immediate.relationship_type, immediate.start_date), ("government_assignment", "1941-12-03"))
        self.assertEqual({a.relationship_type for a in activities}, {"government_assignment", "student", "unknown"})
        self.assertTrue(all(a.employer_name_status is None and not a.last_civilian_pre_service for a in activities))

    def test_namesakes_are_not_public_facts_and_original_box_is_preserved(self):
        held = [c for c in self.bundle.claims if c.person_id != closing.ADELAIDE]
        self.assertEqual(len(held), 5)
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" and c.affiliation_key is None for c in held))
        self.assertTrue(any("Box 317" in (p.next_action or "") for p in self.bundle.person_updates))
        self.assertFalse(any(p.research_status == "no_reliable_result_after_protocol" for p in self.bundle.person_updates))
