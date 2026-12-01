"""Keep a firsthand posting chronology separate from unattributed OSS timing."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class Page151ForstenTests(unittest.TestCase):
    def test_the_memoir_byline_does_not_merge_the_adjacent_basel_account(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page151-forsten_batch-1199_2026-12-01.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data.research_attempts), 1)
        self.assertEqual(len(data.claims), 2)
        self.assertEqual(len(data.affiliations), 2)
        caracas, ankara = data.affiliations
        self.assertEqual((caracas.city, caracas.start_date, caracas.end_date), ("Caracas", "1940", "1942-06-21"))
        self.assertEqual((ankara.city, ankara.start_date, ankara.end_date), ("Ankara", "1942-07", None))
        self.assertEqual(ankara.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertTrue(all(a.identity_confidence == "probable" and a.publication_status == "publish_qualified"
                            and a.claim_confidence == "medium" and a.employer_name_status == "named"
                            and not (a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in data.affiliations))
        self.assertNotIn("Basel", {a.city for a in data.affiliations})
        self.assertIn("Janice Plowman", data.research_attempts[0].rejection_reasons)
