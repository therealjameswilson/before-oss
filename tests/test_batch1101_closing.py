import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1101_page191_closing as closing
from scripts import generate_batch1101_page191_opening as opening


class Page191ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = closing.build()
        cls.bundle = EvidenceBundle.model_validate(cls.payload)

    def test_two_bundles_cover_each_printed_row_once(self):
        self.assertEqual(json.loads(closing.OUTPUT.read_text(encoding="utf-8")), self.payload)
        rows = [int(a["key"].rsplit("-", 1)[1]) for batch in (opening.build()[0], self.payload)
                for a in batch["research_attempts"]]
        self.assertEqual(sorted(rows), list(range(1, 47)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 30)
        self.assertTrue(all(p.manual_review_required and p.archival_review_priority == "high"
                            and not p.personnel_file_reviewed for p in self.bundle.person_updates))

    def test_hamlisch_school_and_army_are_not_employers_or_immediate(self):
        rows = self.bundle.affiliations
        self.assertEqual({a.person_id for a in rows}, {closing.HAMLISCH})
        self.assertEqual([a.relationship_type for a in rows], ["student", "military_assignment"])
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in rows))
        self.assertEqual(rows[0].organization_name_as_found, "Czech Polytechnic Institute at Brunn")
        self.assertEqual(rows[1].organization_name_as_found, "AUS")
        self.assertEqual(rows[1].claim_confidence, "medium")
        self.assertEqual(rows[1].pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertIn("conditional North Dakota offer", next(a.research_notes for a in self.bundle.research_attempts
                                                             if a.person_id == closing.HAMLISCH))

    def test_namesake_comparisons_are_withheld_from_public_profiles(self):
        for claim in self.bundle.claims:
            self.assertEqual(len({s.source_key for s in claim.sources}), len(claim.sources))
            if claim.person_id != closing.HAMLISCH:
                self.assertEqual(claim.publication_status, "withheld_low_confidence")
                self.assertIsNone(claim.affiliation_key)
