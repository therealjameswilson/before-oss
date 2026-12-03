"""Regression checks for Box 570 role types, chronology, and identity conflicts."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1306_box570_recheck import (
    CASES, CCC, EDWARD, JAMES, LOUIS, MIS, OBIT, OISHI, OLE, OUT, PATRICK, TITO, WARREN,
)


class Box570ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempt={int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people={p.person_id:p for p in cls.bundle.person_updates}
        cls.sources={s.key:s.stable_url for s in cls.bundle.sources}
        cls.claims={c.affiliation_key:c for c in cls.bundle.claims if c.affiliation_key}

    def roles(self,r):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempt[r].person_id]

    def citations(self,a):
        return {self.sources[s.source_key]:s.support_type for s in self.claims[a.key].sources}

    def test_cohort_and_citation_status_counts(self):
        self.assertEqual(CASES.keys(),self.attempt.keys())
        self.assertEqual(23,len(self.people))
        self.assertEqual(20,sum(v[2]=="no_reliable_result_after_protocol" for v in CASES.values()))
        self.assertEqual(6,self.attempt[EDWARD].attempt_number)
        self.assertEqual({28,31,33},set(range(16,42))-self.attempt.keys())
        self.assertEqual(Counter(high=3,medium=10,conflicting=1),
                         Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertFalse(any(a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_ogren_has_separate_civilian_work_and_military_predecessor(self):
        ccc,army,college=self.roles(WARREN)
        self.assertEqual(("Civilian Conservation Corps","employment","high"),(ccc.organization_name_as_found,ccc.relationship_type,ccc.claim_confidence))
        self.assertEqual("supports",self.citations(ccc)[OBIT])
        self.assertEqual("context_only",self.citations(ccc)[CCC])
        self.assertFalse(ccc.immediate_pre_oss)
        self.assertEqual(("military_assignment","explicit_immediate",True,None),
                         (army.relationship_type,army.pre_oss_temporal_basis,army.immediate_pre_oss,army.start_date))
        self.assertEqual(("student","medium",None),(college.relationship_type,college.claim_confidence,college.start_date))

    def test_contradictory_cards_retained_without_employment_or_date_choice(self):
        claims=[c for c in self.bundle.claims if c.person_id==self.attempt[LOUIS].person_id]
        conflict,=claims
        self.assertEqual(("conflicting","conflicting",None),
                         (conflict.claim_confidence,conflict.publication_status,conflict.affiliation_key))
        self.assertIn("1940",conflict.claim_text)
        self.assertIn("1942",conflict.claim_text)
        self.assertFalse(self.roles(LOUIS))
        self.assertEqual("conflicting_sources",self.people[conflict.person_id].research_status)

    def test_work_categories_and_screening_are_not_named_employment(self):
        self.assertEqual(1,len(self.roles(EDWARD)))
        for who,label in ((JAMES,"Financial-institution clerks"),(OLE,"Occupations in automobile manufacturing"),(TITO,"Photographers")):
            cat,=[a for a in self.roles(who) if not a.organization_key]
            self.assertTrue(cat.role_title.startswith(label))
            self.assertIsNone(cat.employer_name_status)
        tulare,=self.roles(OISHI)
        self.assertEqual(("unknown","probable","publish_qualified"),(tulare.relationship_type,tulare.identity_confidence,tulare.publication_status))
        self.assertIn("not an enlistment",self.attempt[OISHI].rejection_reasons)
        corps,=self.roles(PATRICK)
        self.assertEqual("temporal_relation_uncertain",corps.pre_oss_temporal_basis)
        self.assertFalse(corps.immediate_pre_oss)
        civil=[a for a in self.bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual([ccc.person_id for ccc in self.roles(WARREN) if ccc.relationship_type=="employment"],
                         [a.person_id for a in civil])

    def test_okamoto_training_separate_from_predating_army_entry(self):
        beginning,_,class_roster=self.roles(TITO)
        self.assertEqual(("1941-04-09","high","documented_prewar"),(beginning.start_date,beginning.claim_confidence,beginning.pre_oss_temporal_basis))
        self.assertEqual(("1942-12","medium","temporal_relation_uncertain"),(class_roster.start_date,class_roster.claim_confidence,class_roster.pre_oss_temporal_basis))
        self.assertEqual("supports",self.citations(class_roster)[MIS])
