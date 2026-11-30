from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1157_page247_closing import CASES, OUT


class Page247ClosingTests(unittest.TestCase):
    def test_remaining_cases_all_have_an_outcome_without_promoting_leads(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        attempts = {int(a.key.rsplit("-", 1)[1]): a for a in bundle.research_attempts}
        self.assertEqual(set(CASES), set(attempts))
        self.assertEqual(22, len({a.person_id for a in attempts.values() if a.attempt_number == 1}))
        self.assertEqual({"needs_identity_review": 10, "requires_archival_review": 12},
                         Counter(u.research_status for u in bundle.person_updates))
        self.assertFalse(bundle.claims or bundle.affiliations or bundle.organizations)
        self.assertIn("literal A-prefixed field found no qualified agreement", attempts[5].research_notes)
        self.assertIn("24 Army name hits", attempts[32].research_notes)
        self.assertEqual(4, attempts[32].sources_reviewed)
        self.assertIn("Discovery pointer only:", attempts[23].research_notes)
        self.assertEqual(2, attempts[23].sources_reviewed)
