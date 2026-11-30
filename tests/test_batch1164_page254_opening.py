import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1164_page254_opening import OUT


class Page254OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_distinct_immediate_and_last_civilian_pairs(self):
        b = self.bundle
        self.assertEqual((3,14), (len(b.research_attempts), len(b.claims)))
        immediate = {a.person_id:a for a in b.affiliations if a.immediate_pre_oss}
        last = {a.person_id:a for a in b.affiliations if a.last_civilian_pre_service}
        self.assertEqual(set(immediate),set(last))
        self.assertEqual({"government_assignment","military_assignment"},
                         {a.relationship_type for a in immediate.values()})
        self.assertEqual({"Yale University","Edgewood School"}, {a.organization_name_as_found for a in last.values()})
        self.assertTrue(all(a.relationship_type=="employment" and not a.immediate_pre_oss for a in last.values()))

    def test_knight_candidate_does_not_register_as_verified_employment(self):
        b = self.bundle
        role, = [a for a in b.affiliations if a.organization_name_as_found=="Bellows and Company"]
        self.assertEqual(("probable","medium","publish_qualified"),
                         (role.identity_confidence,role.claim_confidence,role.publication_status))
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
        update, = [u for u in b.person_updates if u.person_id==role.person_id]
        self.assertEqual("needs_identity_review",update.research_status)
