"""Cross-page duplicate, identity conflicts and qualified timelines for Box 604."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1340_box604_closeout import (
    CASES, JOEL, OUT, PICCO, PICHON, PICINICH, PICKARD, PICKUP, PICKUS, PIEK, PON,
)


class Box604CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {
            int(a.key.split("-")[1][1:])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
            for a in cls.bundle.research_attempts
        }

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def status(self,k):
        return next(p.research_status for p in self.bundle.person_updates if p.person_id==self.people[k])

    def test_two_printed_pickus_rows_are_one_research_checkpoint(self):
        self.assertEqual(set(CASES),self.people.keys())
        self.assertNotIn(PON,self.people)
        self.assertEqual(24,len(set(self.people.values())))
        reserve, = self.roles(PICKUS)
        self.assertEqual(("Enlisted Reserve Corps entry","1942-11-17"),(reserve.role_title,reserve.start_date))
        self.assertTrue(any("Printed p. 369, row 1" in s.locator and s.key.endswith("pickus-continuation")
                            for s in self.bundle.sources))

    def test_preexisting_employer_and_contradictory_sources_are_preserved(self):
        self.assertEqual("verified_employer_found",self.status(PICKARD))
        self.assertEqual("conflicting_sources",self.status(PIEK))
        self.assertTrue(all(not self.roles(k) for k in (JOEL,PIEK,PICCO,PICKARD)))
        pichon, = self.roles(PICHON)
        self.assertEqual("1942-03-07",pichon.start_date)

    def test_training_selection_is_not_attendance_or_immediate_transfer(self):
        army,occupation,battalion = self.roles(PICINICH)
        self.assertEqual(("military_assignment","unknown","military_assignment"),
                         (army.relationship_type,occupation.relationship_type,battalion.relationship_type))
        self.assertIn("not attendance",battalion.research_notes)
        self.assertFalse(battalion.immediate_pre_oss)
        self.assertEqual("temporal_relation_uncertain",battalion.pre_oss_temporal_basis)

    def test_unnamed_early_insurer_is_qualified_and_separate_from_waves(self):
        secretarial,waves = self.roles(PICKUP)
        self.assertEqual(("employment","unnamed","probable","publish_qualified"),
                         (secretarial.relationship_type,secretarial.employer_name_status,
                          secretarial.identity_confidence,secretarial.publication_status))
        self.assertIsNone(secretarial.organization_key)
        self.assertEqual(("military_assignment","1942-12"),(waves.relationship_type,waves.start_date))
        self.assertEqual("needs_identity_review",self.status(PICKUP))
        self.assertEqual(Counter(medium=12),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
