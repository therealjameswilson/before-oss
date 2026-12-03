"""Protect the Box 600 source, claim and filing distinctions."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1336_box600_closeout import (
    CASES, CHARLES, JOSEPH, OUT, PETROU, PETROVICH, PETROW, VINCENZO,
)


class Box600CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,r):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[r]]

    def test_bounded_index_coverage_does_not_assign_shared_cards(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(32,len(set(self.people.values())))
        self.assertFalse(any(self.roles(k) for k in (5,6,7,12,13,16,23) if k in self.people))
        self.assertEqual(Counter(requires_archival_review=19,needs_identity_review=4,needs_temporal_review=7,
                                 occupation_only_found=1,documented_prewar_employer_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_gulf_oil_has_cited_earlier_employment_and_is_distinct_from_wpa(self):
        gulf,wpa,mexico=self.roles(VINCENZO)
        self.assertEqual(("employment","named","high","Venezuela","1935"),
                         (gulf.relationship_type,gulf.employer_name_status,gulf.claim_confidence,gulf.country,gulf.end_date))
        org,=[o for o in self.bundle.organizations if o.key==gulf.organization_key]
        self.assertEqual(("Gulf Oil Company","oil and gas company"),(org.canonical_name,org.organization_type))
        claim,=[c for c in self.bundle.claims if c.affiliation_key==gulf.key]
        self.assertTrue(any(s.source_key.endswith("vincenzo-expedition") and s.support_type=="supports" for s in claim.sources))
        self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in (gulf,wpa,mexico)))
        self.assertEqual(("government_assignment","unknown",None),
                         (wpa.relationship_type,mexico.relationship_type,mexico.organization_key))

    def test_corrections_do_not_infer_salary_or_transfer(self):
        station,=self.roles(PETROU)
        self.assertEqual(("professional_affiliation",True,None),
                         (station.relationship_type,station.immediate_pre_oss,station.employer_name_status))
        army,_,pending=self.roles(CHARLES)
        self.assertEqual("1942-04-28",army.start_date)
        self.assertFalse(pending.immediate_pre_oss)
        self.assertEqual(("charles-petrullo-air-service-command-b752",None), (pending.key,pending.end_date))

    def test_school_magazine_and_civic_roles_are_not_employers(self):
        western,=self.roles(PETROVICH)
        sons,school,editor,navy,accounting=self.roles(PETROW)
        self.assertEqual(("student","student","professional_affiliation","military_assignment","professional_affiliation"),
                         (western.relationship_type,school.relationship_type,editor.relationship_type,navy.relationship_type,
                          accounting.relationship_type))
        self.assertIsNone(accounting.organization_key)
        self.assertEqual(("1936","1939-08"),(sons.start_date,sons.end_date))

    def test_earlier_sales_and_army_occupation_code_are_preserved_separately(self):
        army,trade,sales=self.roles(JOSEPH)
        self.assertEqual(("1940-11-26","high"), (army.start_date,army.claim_confidence))
        self.assertEqual(("unknown","unknown"),(trade.relationship_type,sales.relationship_type))
        self.assertFalse(any(a.organization_key for a in (trade,sales)))
        self.assertEqual(Counter(confirmed=1,high=9,medium=20),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
