import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1161_page251_kishinami import ID, OUT


class KishinamiTests(unittest.TestCase):
    def test_recruitment_roster_is_not_an_order_or_a_civilian_employer(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        military, founder = bundle.affiliations
        self.assertEqual({ID}, {military.person_id, founder.person_id})
        self.assertEqual(("military_assignment", "confirmed", "published"),
                         (military.relationship_type,military.claim_confidence,military.publication_status))
        self.assertIn("not a transfer order",military.research_notes)
        self.assertEqual(("professional_affiliation", "medium", "publish_qualified"),
                         (founder.relationship_type,founder.claim_confidence,founder.publication_status))
        self.assertIsNone(founder.start_date)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in bundle.affiliations))
        self.assertTrue(all(len(claim.sources)==5 for claim in bundle.claims))
        self.assertEqual(2,bundle.research_attempts[0].attempt_number)
