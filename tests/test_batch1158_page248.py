from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1158_page248_first import CASES as FIRST_CASES, OUT as FIRST
from scripts.generate_batch1158_page248_closing import CASES as FINAL_CASES, OUT as FINAL


class Page248Tests(unittest.TestCase):
    def setUp(self):
        self.first = EvidenceBundle.model_validate_json(FIRST.read_text(encoding="utf-8"))
        self.final = EvidenceBundle.model_validate_json(FINAL.read_text(encoding="utf-8"))

    def test_disjoint_full_page_and_remaining_uncertainty(self):
        self.assertEqual(set(range(1,47))-{23}, set(FIRST_CASES)|set(FINAL_CASES))
        self.assertFalse(set(FIRST_CASES)&set(FINAL_CASES))
        attempts = self.first.research_attempts + self.final.research_attempts
        self.assertEqual(45, len({a.person_id for a in attempts if a.attempt_number==1}))
        statuses = Counter(u.identity_status for u in self.first.person_updates)
        self.assertEqual(1, statuses["conflicting"])
        visits = {int(a.key.rsplit("-",1)[1]):a for a in self.final.research_attempts}
        self.assertIn("Box 423", visits[3].next_action)
        self.assertIn("printed image ends in m", visits[22].research_notes)
        self.assertIn("original page gives Toshiniro", visits[34].research_notes)

    def test_transfer_and_school_not_civilian_employment(self):
        roles = {a.key.split("-first-")[1]:a for a in self.first.affiliations}
        self.assertEqual(11,len(roles))
        self.assertEqual(1,sum(a.immediate_pre_oss for a in roles.values()))
        self.assertTrue(all(not a.last_civilian_pre_service for a in roles.values()))
        self.assertEqual("military_assignment",roles["4-army"].relationship_type)
        self.assertEqual("explicit_immediate",roles["4-army"].pre_oss_temporal_basis)
        self.assertEqual("student",roles["4-school"].relationship_type)
        self.assertEqual("Eastern Kentucky State College",roles["4-school"].organization_name_as_found)
        self.assertFalse(roles["25-army"].immediate_pre_oss)
        self.assertIsNone(roles["1-correspondent"].organization_key)
        self.assertEqual("high",roles["25-school"].claim_confidence)
        kida={a.key.split("-closing-")[1]:a for a in self.final.affiliations}
        self.assertEqual({"english-role","oberlin-role"},set(kida))
        self.assertIsNone(kida["english-role"].organization_key)
        self.assertEqual("student",kida["oberlin-role"].relationship_type)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in kida.values()))
