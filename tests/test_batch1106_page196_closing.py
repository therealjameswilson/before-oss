"""Guard the page 196 dispositions and limits of the named evidence."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1106_page196_closing as closing


class Page196ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_first_and_followup_reviews_remain_separate(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len(self.bundle.person_updates), 21)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1}), 21)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 2},
                         {closing.JAMES_CIVILIAN, closing.JAMES_BLANK})

    def test_fortune_staff_and_freelance_are_distinct(self):
        staff, freelance = self.bundle.affiliations
        self.assertEqual(staff.person_id, closing.RICHARD)
        self.assertEqual(staff.employer_name_status, "named")
        self.assertEqual(staff.organization_name_as_found, "Fortune")
        self.assertEqual(staff.start_date, "1936")
        self.assertIn("hiring year differs", staff.date_precision or "")
        self.assertEqual(freelance.relationship_type, "self_employment")
        self.assertIsNone(freelance.organization_key)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_other_biographies_remain_withheld(self):
        self.assertTrue(all(c.publication_status == "withheld_low_confidence"
                            for c in self.bundle.claims if c.person_id != closing.RICHARD))
        self.assertFalse(any(p.commissioned_officer is not None or p.replace_name_variants for p in self.bundle.person_updates))
