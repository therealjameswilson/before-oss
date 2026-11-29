"""Cover the closed 46-row cohort and the substance of the last additions."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1107_page197_army as army
from scripts import generate_batch1107_page197_opening as opening
from scripts import generate_batch1107_page197_z_closing as closing


class Page197ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_first_and_followup_outcomes_have_their_own_attempts(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        first = [a.person_id for data in [opening.build(), army.build()[0], closing.build()]
                 for a in EvidenceBundle.model_validate(data).research_attempts if a.attempt_number == 1]
        self.assertEqual((len(first), len(set(first))), (45, 45))
        self.assertNotIn(opening.RICHARD, first)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 2}, {opening.HASKELL})

    def test_two_named_employers_are_distinct_from_volunteering(self):
        self.assertEqual({a.person_id for a in self.bundle.affiliations if a.relationship_type == "employment"},
                         {opening.HASKELL, closing.HATCHER})
        self.assertEqual({a.person_id for a in self.bundle.affiliations if a.relationship_type == "volunteer"}, {closing.HASTINGS})
        self.assertTrue(all(not a.last_civilian_pre_service and not a.immediate_pre_oss for a in self.bundle.affiliations))

    def test_ambiguous_records_are_not_claims_of_employment(self):
        holds = [p for p in self.bundle.person_updates if p.research_status == "needs_identity_review"]
        self.assertEqual(len(holds), 18)
        self.assertTrue(all(c.publication_status == "withheld_low_confidence"
                            for c in self.bundle.claims if c.person_id in {p.person_id for p in holds}))
