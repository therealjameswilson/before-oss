"""Check archival scope, separate identities, and the source-specific chronology."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1337_box601_closeout import (
    CASES, GEORGE, HAROLD, LON, LT, OTTO, OUT, PEYRONEL, PFAFF, ROBERT,
)


class Box601CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[1][1:])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [r for r in self.bundle.affiliations if r.person_id==self.people[k]]

    def test_scope_and_dispositions(self):
        self.assertEqual(set(CASES),self.people.keys())
        self.assertEqual(28,len(set(self.people.values())))
        self.assertNotIn(36637,self.people)
        self.assertNotIn(36720,self.people)
        self.assertEqual(Counter(requires_archival_review=11,needs_temporal_review=11,
                                 needs_identity_review=5,documented_prewar_employer_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_unresolved_candidates_do_not_gain_public_roles(self):
        self.assertNotEqual(self.people[GEORGE],self.people[LT])
        self.assertEqual(2,len(self.roles(GEORGE)))
        self.assertFalse(any(self.roles(k) for k in (ROBERT,LT,LON,HAROLD,PFAFF)))
        pfaff=next(u for u in self.bundle.person_updates if u.person_id==self.people[PFAFF])
        self.assertEqual(("probable","needs_identity_review"),(pfaff.identity_status,pfaff.research_status))

    def test_otto_was_civilian_at_selection_and_army_induction_is_not_pre_oss(self):
        status,=self.roles(OTTO)
        self.assertEqual(("Civilian at OSS selection","unknown","1944-02-21","high","strongly_date_bounded"),
                         (status.role_title,status.relationship_type,status.start_date,status.claim_confidence,
                          status.pre_oss_temporal_basis))
        self.assertIn("May 9",status.research_notes)
        self.assertIsNone(status.organization_key)
        self.assertIsNone(status.employer_name_status)

    def test_resistance_roles_are_not_employment_or_immediate_transfer(self):
        combat,akak=self.roles(PEYRONEL)
        self.assertEqual(("volunteer","professional_affiliation"),(combat.relationship_type,akak.relationship_type))
        self.assertTrue(all(r.claim_confidence=="medium" and not r.immediate_pre_oss
                            and r.pre_oss_temporal_basis=="temporal_relation_uncertain" for r in (combat,akak)))

    def test_codes_are_distinct_from_reserve_entry_without_an_employer(self):
        for k in (36639,36641):
            self.assertEqual("Enlisted Reserve Corps entry",self.roles(k)[0].role_title)
        self.assertEqual(1,len(self.roles(36639)))
        self.assertEqual(2,len(self.roles(36710)))
        self.assertEqual("unknown",self.roles(36710)[1].relationship_type)
        self.assertTrue(all(not r.immediate_pre_oss and not r.last_civilian_pre_service
                            and not r.employer_name_status for r in self.bundle.affiliations))
        self.assertEqual(Counter(high=1,medium=19),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
