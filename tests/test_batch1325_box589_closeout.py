"""Check Box 589 coverage and the separation of Army identity from a civilian candidate."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1325_box589_closeout import ARCHIMEDES, GARDNER, JERE, JOSEPH, OUT


class Box589CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = OUT.read_text(encoding="utf-8")
        cls.bundle = EvidenceBundle.model_validate_json(cls.raw)
        cls.people_by_row = {}
        for attempt in cls.bundle.research_attempts:
            _, p, _, r = attempt.key.split("-")
            cls.people_by_row[int(p[1:])*100+int(r)] = attempt.person_id

    def roles(self, k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people_by_row[k]]

    def test_all_twenty_rows_across_the_page_break(self):
        self.assertEqual(set(range(35938,35947)) | set(range(36001,36012)), self.people_by_row.keys())
        self.assertEqual(20,len(set(self.people_by_row.values())))

    def test_gardner_candidate_affiliations_are_individually_qualified(self):
        roles=self.roles(GARDNER)
        army=[a for a in roles if a.identity_confidence=="high_confidence"]
        self.assertEqual({"military_assignment","unknown"},{a.relationship_type for a in army})
        candidate=[a for a in roles if a.identity_confidence=="probable"]
        self.assertEqual({"employment","student","government_assignment"},{a.relationship_type for a in candidate})
        self.assertTrue(all(a.claim_confidence=="medium" and a.publication_status=="publish_qualified" for a in candidate))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
        london=next(a for a in candidate if a.relationship_type=="government_assignment")
        self.assertEqual("temporal_relation_uncertain",london.pre_oss_temporal_basis)

    def test_former_rejection_is_corrected_in_place(self):
        claim=next(c for c in self.bundle.claims if c.key=="identity-gardner-patterson-b738")
        self.assertEqual(self.people_by_row[GARDNER],claim.person_id)
        self.assertEqual("identity",claim.claim_type)
        self.assertIn("plausible but unconfirmed match",claim.claim_text)
        self.assertFalse(any(s.support_type=="contradicts" for s in claim.sources))

    def test_postwar_and_unverified_leads_supply_no_occupation(self):
        self.assertFalse(self.roles(35944))
        self.assertFalse(self.roles(ARCHIMEDES))
        self.assertEqual(2,len(self.roles(JERE)), "duplicate cards must not duplicate the claims")
        self.assertNotIn("1946-01-26",self.raw)

    def test_occupational_categories_are_not_employers(self):
        student=next(a for a in self.roles(35943) if a.relationship_type=="student")
        self.assertIsNone(student.organization_key)
        driver=next(a for a in self.roles(JOSEPH) if a.relationship_type=="unknown")
        self.assertIn("drivers",driver.role_title)
        self.assertIsNone(driver.organization_key)
        self.assertEqual(Counter(medium=17),Counter(c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1325-")))
