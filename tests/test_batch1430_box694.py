"""Check that Box 694's dated evidence does not overstate the work sequence."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1430_box694_closeout import CODES, OUT, ROWS, roles


class Batch1430Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_closeout_covers_every_filing_once_without_promoting_shared_identifier(self):
        self.assertEqual(set(ROWS), set(range(5, 39)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 34)
        self.assertEqual(len(CODES), 14)
        self.assertEqual(len(self.bundle.affiliations), 41)
        self.assertEqual(len(self.bundle.claims), 41)
        for row in (7, 10, 28, 37):
            self.assertFalse(roles(row))

    def test_attendance_and_newspaper_contributions_are_not_employment(self):
        old = next(a for a in self.bundle.affiliations if a.key == "dorothea-seelye-bryn-mawr-b856")
        self.assertEqual(old.relationship_type, "student")
        self.assertIn("degree history under review", old.role_title)
        self.assertEqual(roles(22)[0]["kind"], "student")
        writing = next(a for a in self.bundle.affiliations if a.role_title == "Newspaper writer")
        self.assertEqual(writing.relationship_type, "professional_affiliation")
        self.assertIsNone(writing.employer_name_status)
        self.assertFalse(writing.last_civilian_pre_service or writing.immediate_pre_oss)

    def test_two_dated_military_contexts_do_not_date_departure_or_transfer(self):
        nbc = next(a for a in self.bundle.affiliations if a.key == "manuel-segal-nbc-b857")
        self.assertTrue(nbc.last_civilian_pre_service)
        self.assertFalse(nbc.immediate_pre_oss)
        self.assertIsNone(nbc.end_date)
        waac = next(c for c in self.bundle.claims if c.key == "fumiko-segawa-waac-immediate-b857")
        self.assertEqual({s.source_key.rsplit("-", 1)[-1] for s in waac.sources if s.support_type == "context_only"},
                         {"snelling", "pacific"})
        self.assertNotIn("Fort Snelling", [a.organization_name_as_found for a in self.bundle.affiliations])

    def test_gerhart_seger_keeps_earlier_newspapers_and_public_office_distinct(self):
        posts = [a for a in self.bundle.affiliations if a.key.startswith("b1430-box694-31-")]
        self.assertEqual(len(posts), 6)
        self.assertEqual(len({a.organization_key for a in posts}), 6)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in posts))
        self.assertEqual(next(a for a in posts if a.role_title == "Elected representative").relationship_type,
                         "government_assignment")
