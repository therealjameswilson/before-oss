"""Check Box 614 scope, Pot's time bases and separated duplicate candidates."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1350_box614_closeout import ARMY, OUT, POSNI_1, POSNI_2, POT, POTTBERG, RANGES


class Box614Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_scope_has_every_row_and_excludes_neighbor(self):
        self.assertEqual({p*100+r for p,rs in RANGES.items() for r in rs},set(self.people))
        self.assertNotIn(37436,self.people)
        self.assertEqual(24,len(set(self.people.values())))
        self.assertEqual(Counter(high=4,medium=17),Counter(c.claim_confidence for c in self.bundle.claims))

    def test_pot_study_earlier_service_and_resistance_remain_distinct(self):
        roles=self.roles(POT)
        self.assertEqual(7,len(roles))
        student,=[a for a in roles if a.relationship_type=="student"]
        self.assertIsNone(student.organization_key)
        recall,=[a for a in roles if a.start_date=="1939"]
        self.assertEqual(("1940","military_assignment"),(recall.end_date,recall.relationship_type))
        resistance,=[a for a in roles if a.relationship_type=="volunteer"]
        self.assertFalse(resistance.last_civilian_pre_service)

    def test_pot_revisions_reuse_existing_stable_ids(self):
        by_key={a.key:a for a in self.roles(POT)}
        cemsto=by_key["leendert-pot-cemsto-b769"]
        self.assertEqual(("1939","documented_prewar"),(cemsto.end_date,cemsto.pre_oss_temporal_basis))
        self.assertTrue(cemsto.last_civilian_pre_service)
        self.assertFalse(cemsto.immediate_pre_oss)
        bi=by_key["leendert-pot-bi-liaison-b769"]
        self.assertIn("August 17, 1943",bi.date_precision)
        self.assertIsNone(bi.start_date)
        self.assertEqual("temporal_relation_uncertain",bi.pre_oss_temporal_basis)

    def test_posniak_contemporary_context_is_not_a_merger(self):
        self.assertNotEqual(self.people[POSNI_1],self.people[POSNI_2])
        self.assertEqual([],self.roles(POSNI_2))
        entry,occup=self.roles(POSNI_1)
        self.assertIn("commissioning",entry.research_notes)
        self.assertIn("Professional occupations",occup.role_title)
        self.assertIsNone(occup.organization_key)
        claim=next(c for c in self.bundle.claims if c.affiliation_key==entry.key)
        cooperator,=[s for s in claim.sources if s.source_key.endswith("posniak-cooperator")]
        self.assertEqual("context_only",cooperator.support_type)

    def test_army_categories_never_name_institution_or_employer(self):
        for r in ARMY:
            entry,civil=self.roles(r)
            self.assertFalse(entry.immediate_pre_oss or civil.last_civilian_pre_service)
            self.assertIsNone(civil.organization_key)
            self.assertIsNone(civil.employer_name_status)
            self.assertEqual("high" if r==POTTBERG else "medium",entry.claim_confidence)
        self.assertEqual("student",self.roles(37432)[1].relationship_type)
        self.assertIn("Authors, editors and reporters",self.roles(POTTBERG)[1].role_title)
