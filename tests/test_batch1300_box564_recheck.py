from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1300_box564_recheck import (
    CARDS, CASES, INTERVIEW, NORTH, NOTTOLI, NOVAK, OUT, ROUTE,
)


class Box564ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people={p.person_id:p for p in cls.bundle.person_updates}
        cls.sources={s.key:s.stable_url for s in cls.bundle.sources}
        cls.claims={c.affiliation_key:c for c in cls.bundle.claims}

    def pid(self,row):
        return self.attempts[row].person_id

    def test_cohort_and_research_statuses(self):
        self.assertEqual(CARDS.keys()|CASES.keys(),self.attempts.keys())
        self.assertEqual(Counter(verified_employer_found=1,needs_temporal_review=3,
                                 occupation_only_found=4,requires_archival_review=4,needs_identity_review=6),
                         Counter(p.research_status for p in self.people.values()))
        self.assertFalse(any(a.person_id==self.pid(NOVAK) for a in self.bundle.affiliations))
        self.assertIn("code 958",self.attempts[NOVAK].rejection_reasons)
        self.assertIn("as-printed",self.attempts[11].rejection_reasons)

    def test_north_distinguishes_navy_from_last_civilian_employer(self):
        p=self.people[self.pid(NORTH)]
        self.assertEqual("commissioned_naval_officer",p.personnel_category)
        roles={a.role_title:a for a in self.bundle.affiliations if a.person_id==p.person_id}
        self.assertEqual(4,len(roles))
        circus=roles["Vice president and assistant to the president"]
        self.assertTrue(circus.last_civilian_pre_service)
        self.assertFalse(circus.immediate_pre_oss)
        self.assertEqual(("employment","named","high"),
                         (circus.relationship_type,circus.employer_name_status,circus.claim_confidence))
        self.assertIn(ROUTE,{self.sources[l.source_key] for l in self.claims[circus.key].sources})
        navy=roles["Called to active naval duty"]
        self.assertEqual(("military_assignment","probable_immediate","medium"),
                         (navy.relationship_type,navy.pre_oss_temporal_basis,navy.claim_confidence))
        self.assertTrue(navy.immediate_pre_oss)

    def test_nottoli_direct_predecessor_and_no_civilian_claim(self):
        p=self.people[self.pid(NOTTOLI)]
        self.assertEqual("confirmed",p.identity_status)
        self.assertEqual(["Leroy G. Nottoli"],p.name_variants)
        roles=[a for a in self.bundle.affiliations if a.person_id==p.person_id]
        self.assertEqual(2,len(roles))
        immediate,=tuple(a for a in roles if a.immediate_pre_oss)
        self.assertEqual(("A-2 Section, MATAF","explicit_immediate","confirmed"),
                        (immediate.organization_name_as_found,immediate.pre_oss_temporal_basis,immediate.claim_confidence))
        c=self.claims[immediate.key]
        self.assertEqual({INTERVIEW},{self.sources[l.source_key] for l in c.sources if l.support_type=="supports"})
        self.assertTrue(all(a.relationship_type=="military_assignment" and not a.last_civilian_pre_service for a in roles))
        self.assertIn("incompatible dates",c.temporal_assessment)
        self.assertEqual(Counter(high=4,confirmed=1,medium=9),Counter(c.claim_confidence for c in self.bundle.claims))
