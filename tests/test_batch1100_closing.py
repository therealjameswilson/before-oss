import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1100_page190_closing as closing
from scripts import generate_batch1100_page190_focused as focused
from scripts import generate_batch1100_page190_opening as opening


class Page190ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = closing.build()
        cls.bundle = EvidenceBundle.model_validate(cls.payload)

    def test_three_bundles_cover_46_printed_rows_exactly_once(self):
        self.assertEqual(self.payload, json.loads(closing.OUTPUT.read_text(encoding="utf-8")))
        rows = [int(a["key"].rsplit("-", 1)[1]) for data in (opening.build()[0], focused.build()[0], self.payload)
                for a in data["research_attempts"]]
        self.assertEqual(sorted(rows), list(range(1, 47)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 25)

    def test_archive_destinations_are_assessed_not_examined(self):
        self.assertEqual(
            {p.research_status for p in self.bundle.person_updates},
            {"needs_identity_review", "requires_archival_review"},
        )
        self.assertTrue(all(p.archival_review_priority == "high" and p.manual_review_required
                            and not p.personnel_file_reviewed for p in self.bundle.person_updates))
        self.assertTrue(all(a.completed_at and a.next_action and a.research_notes and a.sources_reviewed > 0
                            for a in self.bundle.research_attempts))
        self.assertTrue(all("Entry A1-224 Box" in a.next_action for a in self.bundle.research_attempts))

    def test_documented_namesake_and_probable_leads_are_withheld(self):
        self.assertEqual(self.bundle.affiliations, [])
        self.assertEqual(self.bundle.organizations, [])
        self.assertTrue(all(c.claim_confidence == "low" and c.publication_status == "withheld_low_confidence"
                            for c in self.bundle.claims))
        checks = {claim.key.rsplit("-", 1)[1]: claim for claim in self.bundle.claims}
        self.assertEqual(len(checks["23"].sources), 5)
        self.assertIn("non-grantee", checks["23"].evidence_paraphrase)
        self.assertIn("distribution, not staff employment", checks["3"].evidence_paraphrase)
