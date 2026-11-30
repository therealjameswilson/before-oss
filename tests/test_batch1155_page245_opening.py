import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1155_page245_kellis import OUT, PERSON


class Page245OpeningTests(unittest.TestCase):
    def test_kellis_study_and_service_are_cited_without_an_employer(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.assertEqual([PERSON], [a.person_id for a in bundle.research_attempts])
        self.assertEqual({"student", "military_assignment"}, {a.relationship_type for a in bundle.affiliations})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in bundle.affiliations))
        self.assertEqual(2, len(bundle.claims))
        self.assertTrue(all(c.claim_confidence == "high" and len(c.sources) == 3 for c in bundle.claims))
