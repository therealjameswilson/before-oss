"""Batch 1348 tests: verify category boundaries, source upgrades and preserved IDs."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1348_box612_closeout import ARMY, CASES, ELI, EVA, OUT, PORGES


class Box612Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_every_filing_reviewed_and_original_variants_not_rewritten(self):
        self.assertEqual(set(CASES),set(self.people))
        self.assertEqual(33,len(set(self.people.values())))
        self.assertEqual(Counter(high=13,medium=16),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(update.name_variants is None for update in self.bundle.person_updates))

    def test_original_porges_assignment_upgraded_not_duplicated(self):
        affiliations=self.roles(PORGES)
        immediate,=[a for a in affiliations if a.immediate_pre_oss]
        self.assertEqual("karl-porges-10th-mountain-b768",immediate.key)
        self.assertEqual(("1943-11","1944-02"),(immediate.start_date,immediate.end_date))
        self.assertEqual(("explicit_immediate","high", "high_confidence","published"),
                         (immediate.pre_oss_temporal_basis,immediate.claim_confidence,
                          immediate.identity_confidence,immediate.publication_status))
        entry,acting,*_=affiliations
        self.assertEqual("1941-09-24",entry.start_date)
        self.assertIn("Actors and actresses",acting.role_title)
        self.assertIsNone(acting.organization_key)
        self.assertTrue(all(a.relationship_type!="employment" for a in affiliations))
        c=next(c for c in self.bundle.claims if c.key=="assignment-karl-porges-b768")
        self.assertTrue(any(s.source_key.endswith("-porges-bio") for s in c.sources))

    def test_student_citation_from_original_publisher_and_unchanged_scope(self):
        student,=self.roles(EVA)
        self.assertEqual("eva-popovich-student-b767",student.key)
        self.assertTrue(student.immediate_pre_oss)
        self.assertIsNone(student.organization_key)
        self.assertIsNone(student.employer_name_status)
        claim=next(c for c in self.bundle.claims if c.key=="immediate-eva-popovich-student-b767")
        primary,mirror=claim.sources
        self.assertTrue(primary.source_key.endswith("eva-bugle"))
        self.assertEqual("context_only",mirror.support_type)

    def test_army_category_is_not_a_named_job(self):
        before={37335,37339,37343,37404}
        for row in ARMY:
            entry,*civilian=self.roles(row)
            self.assertFalse(entry.immediate_pre_oss)
            self.assertEqual("high" if row in before else "medium",entry.claim_confidence)
            self.assertEqual("documented_prewar" if row in before else "temporal_relation_uncertain",
                             entry.pre_oss_temporal_basis)
            for role in civilian:
                self.assertIsNone(role.organization_key)
                self.assertIsNone(role.employer_name_status)
                self.assertFalse(role.last_civilian_pre_service)
        self.assertEqual(1,len(self.roles(37335)))  # 999 is not an occupation.
        self.assertIn("Aircraft building",self.roles(37343)[1].role_title)
        self.assertEqual("1942-06-15",self.roles(37408)[0].start_date)

    def test_namesakes_and_conflicting_cards_never_create_roles(self):
        for row in (37323,37324,37327,37334,ELI,37344,37346,37407):
            self.assertEqual([],self.roles(row))
        self.assertNotEqual(self.people[37343],self.people[37344])
        self.assertNotEqual(self.people[37323],self.people[37324])
