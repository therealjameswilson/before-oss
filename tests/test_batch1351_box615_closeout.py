"""Check Box 615 research boundaries and published claim guardrails."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1351_box615_closeout import (
    ARMY, ARRIS, DAVIS_ARMY, DAVIS_CIV, EARLIER, JENS, JOHN, JOTI, LOUIS, OUT, PHILIP,
)


class Box615Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_exact_scope_preserves_cross_box_filing(self):
        self.assertEqual({37436,*range(37504,37538)},set(self.people))
        self.assertNotIn(37437,self.people)
        self.assertEqual(35,len(set(self.people.values())))
        self.assertEqual(Counter(high=5,medium=23),Counter(c.claim_confidence for c in self.bundle.claims))

    def test_two_powell_filings_do_not_share_occupational_history(self):
        self.assertNotEqual(self.people[DAVIS_CIV],self.people[DAVIS_ARMY])
        self.assertEqual([],self.roles(DAVIS_CIV))
        entry,bakery=self.roles(DAVIS_ARMY)
        self.assertEqual("1942-07-06",entry.start_date)
        self.assertIn("Reserve entry is not activation",entry.research_notes)
        self.assertIn("bakery products",bakery.role_title)
        self.assertIsNone(bakery.organization_key)

    def test_poulsson_sources_refine_not_duplicate_earlier_records(self):
        roles=self.roles(JENS)
        self.assertEqual(4,len(roles))
        school=next(a for a in roles if a.key=="jens-poulsson-officer-school-b770")
        company=next(a for a in roles if a.key=="jens-poulsson-nic1-b770")
        self.assertEqual("1939",school.start_date)
        self.assertIsNone(school.end_date)
        self.assertEqual("1941-11",company.start_date)
        self.assertTrue(any(a.relationship_type=="student" and a.organization_key is None for a in roles))
        self.assertTrue(any(a.state_or_region=="Østfold" and a.claim_confidence=="high" for a in roles))

    def test_only_dates_before_oss_are_verified_early(self):
        for row in ARMY:
            entry,occupation=self.roles(row)
            self.assertFalse(entry.immediate_pre_oss or occupation.last_civilian_pre_service)
            self.assertIsNone(occupation.organization_key)
            self.assertIsNone(occupation.employer_name_status)
            self.assertEqual("high" if row in EARLIER else "medium",entry.claim_confidence)
        self.assertEqual("student",self.roles(PHILIP)[1].relationship_type)
        self.assertFalse(any("87th" in a.role_title for a in self.roles(ARRIS)))

    def test_ocr_name_lead_conflict_and_post_oss_cards_do_not_get_roles(self):
        for row in (JOHN,JOTI,LOUIS):
            self.assertEqual([],self.roles(row))
        joti=next(u for u in self.bundle.person_updates if u.person_id==self.people[JOTI])
        self.assertIsNone(joti.name_variants)
        self.assertEqual("unresolved",joti.identity_status)
