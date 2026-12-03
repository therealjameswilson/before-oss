from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1298_box562_recheck import (
    CARDS, CASES, INITIALS, NOBLE, NOIA, NONNI, OUT, RESERVE_ID,
)


class Box562ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={(int(a.key.split("-")[1][1:]),int(a.key.rsplit("-",1)[-1])):a
                      for a in cls.bundle.research_attempts}
        cls.people={p.person_id:p for p in cls.bundle.person_updates}

    def pid(self,key):
        return self.attempts[key].person_id

    def test_selected_cohort_and_archival_dispositions(self):
        self.assertEqual(CASES.keys()|CARDS.keys(),self.attempts.keys())
        self.assertEqual(25,len(self.people))
        self.assertEqual(Counter(requires_archival_review=10,needs_identity_review=6,
                                 occupation_only_found=7,needs_temporal_review=2),
                         Counter(p.research_status for p in self.people.values()))
        self.assertEqual("critical",self.people[self.pid(INITIALS)].archival_review_priority)
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))

    def test_distinguishes_reserve_enlistment_from_later_oss_role(self):
        army={a.person_id:a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"}
        self.assertEqual({self.pid(NOBLE),self.pid(NOIA)},army.keys())
        reserve=army[self.pid(NOBLE)]
        self.assertEqual(("1942-05-26","high","documented_prewar"),
                         (reserve.start_date,reserve.claim_confidence,reserve.pre_oss_temporal_basis))
        self.assertEqual("Enlisted Reserve Corps",reserve.organization_name_as_found)
        org=next(o for o in self.bundle.organizations if o.key==reserve.organization_key)
        self.assertEqual(RESERVE_ID,org.organization_id)
        noia=army[self.pid(NOIA)]
        self.assertEqual(("1942-10-21","medium","temporal_relation_uncertain"),
                         (noia.start_date,noia.claim_confidence,noia.pre_oss_temporal_basis))
        for a in self.bundle.affiliations:
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            if a.relationship_type!="military_assignment":
                self.assertIsNone(a.organization_key)
                self.assertIn(a.relationship_type,{"student","unknown"})

    def test_nonni_has_a_wartime_identity_claim_but_no_earlier_affiliation(self):
        pid=self.pid(NONNI)
        self.assertEqual("high_confidence",self.people[pid].identity_status)
        identity=[c for c in self.bundle.claims if c.person_id==pid]
        self.assertEqual(1,len(identity))
        claim=identity[0]
        self.assertEqual("identity",claim.claim_type)
        self.assertIsNone(claim.affiliation_key)
        self.assertEqual(2,sum(link.support_type=="supports" for link in claim.sources))
        self.assertIn("different protected field",self.attempts[NONNI].rejection_reasons)
        self.assertFalse(any(a.person_id==pid for a in self.bundle.affiliations))
        self.assertEqual(Counter(high=2,medium=10),Counter(c.claim_confidence for c in self.bundle.claims))
