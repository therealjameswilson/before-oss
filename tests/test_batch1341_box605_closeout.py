"""Check earlier employment, confirmed officer matches and deliberately open cases."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1341_box605_closeout import (
    ALBERT, CASES, EDWARD, GUIDO, OUT, PIETSCH, PIETSCH_LEAD, PILERT,
)


class Box605CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def update(self,row):
        return next(a for a in self.bundle.person_updates if a.person_id==self.people[row])

    def test_all_box_filings_have_independent_outcomes(self):
        self.assertEqual(set(CASES),self.people.keys())
        self.assertEqual(30,len(set(self.people.values())))
        self.assertEqual(Counter(completed=3,conflicting_sources=1,documented_prewar_employer_found=1,
                                 needs_identity_review=9,needs_temporal_review=10,occupation_only_found=1,
                                 requires_archival_review=5),
                         Counter(p.research_status for p in self.bundle.person_updates))
        self.assertEqual(Counter(confirmed=7,high=1,medium=20),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))

    def test_guido_has_two_named_earlier_employers_and_distinct_student_role(self):
        hoe,murphy,real_estate,palermo=self.roles(GUIDO)
        self.assertEqual(("R. Hoe and Company","1923","1925","named"),
                         (hoe.organization_name_as_found,hoe.start_date,hoe.end_date,hoe.employer_name_status))
        self.assertEqual(("G. M. P. Murphy and Company","1935","1937","named"),
                         (murphy.organization_name_as_found,murphy.start_date,murphy.end_date,murphy.employer_name_status))
        self.assertTrue(all(a.claim_confidence=="confirmed" for a in (hoe,murphy)))
        self.assertIsNone(real_estate.organization_key)
        self.assertEqual(("student","publish_qualified"),(palermo.relationship_type,palermo.publication_status))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in self.roles(GUIDO)))

    def test_pilert_occupation_is_not_a_named_firm_or_self_employment(self):
        broker,army,quartermaster=self.roles(PILERT)
        self.assertEqual(("Canned-food broker","unknown",None),
                         (broker.role_title,broker.relationship_type,broker.organization_key))
        self.assertEqual(("1942-01","1942-12"),(army.start_date,quartermaster.end_date))
        self.assertTrue(all(not a.immediate_pre_oss for a in self.roles(PILERT)))
        self.assertEqual("confirmed",self.update(PILERT).identity_status)

    def test_pietsch_unlinked_filing_and_pikanski_conflict_remain_unresolved(self):
        academy,infantry=self.roles(PIETSCH)
        self.assertEqual(("student","military_assignment"),(academy.relationship_type,infantry.relationship_type))
        self.assertEqual("confirmed",self.update(PIETSCH).identity_status)
        self.assertNotEqual(self.people[PIETSCH_LEAD],self.people[PIETSCH])
        self.assertFalse(self.roles(PIETSCH_LEAD))
        self.assertFalse(self.roles(EDWARD))
        self.assertEqual("conflicting_sources",self.update(EDWARD).research_status)

    def test_filling_station_group_does_not_identify_an_oil_company(self):
        _,occupation=self.roles(ALBERT)
        self.assertIn("Filling-station and parking-lot attendants",occupation.role_title)
        self.assertIsNone(occupation.organization_key)
        self.assertIsNone(occupation.employer_name_status)
