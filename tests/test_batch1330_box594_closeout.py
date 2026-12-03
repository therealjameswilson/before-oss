"""Check Box 594 controls for shared identity, chronology and candidate leads."""

from collections import Counter
import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1330_box594_closeout import (
    ALIAS, CANON, CASES, DECISIONS, OUT, PENDAR, PELEDES, PENETAR, review_rows,
)


class Box594CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=OUT.read_text(encoding="utf-8")
        cls.bundle=EvidenceBundle.model_validate_json(cls.raw)
        cls.people={}
        for attempt in cls.bundle.research_attempts:
            _,page,_,row=attempt.key.split("-")
            cls.people[int(page[1:]),int(row)]=attempt.person_id

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def test_every_filing_is_reviewed_before_linking_the_alias(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(32,len(set(self.people.values())))
        self.assertEqual(Counter(requires_archival_review=18,needs_temporal_review=10,needs_identity_review=3,
                                 documented_prewar_employer_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))
        self.assertEqual(ALIAS,self.people[PELEDES])

    def test_link_decision_preserves_audit_history_and_suppresses_duplicates(self):
        with DECISIONS.open(encoding="utf-8",newline="") as handle:
            rows=list(csv.reader(handle))[1:]
        self.assertEqual([tuple(r) for r in rows],review_rows())
        self.assertEqual(("person_entity",ALIAS,"merge_into:"+CANON),tuple(rows[0][:3]))
        self.assertEqual(Counter({("claim","rejected"):2,("affiliation","rejected"):1}),
                         Counter((r[0],r[2]) for r in rows[1:]))
        confirmed=next(c for c in self.bundle.claims if c.key=="b1330-p362-paledes-peledes-linked")
        self.assertEqual((CANON,"confirmed",4),(confirmed.person_id,confirmed.claim_confidence,len(confirmed.sources)))
        self.assertFalse(self.roles(PELEDES))

    def test_pendar_research_participation_is_not_harvard_employment(self):
        talk,post=self.roles(PENDAR)
        self.assertEqual(("École pratique des hautes études","professional_affiliation",None),
                         (talk.organization_name_as_found,talk.relationship_type,talk.employer_name_status))
        self.assertFalse(talk.immediate_pre_oss)
        self.assertEqual(("government_assignment",None,False),
                         (post.relationship_type,post.end_date,post.immediate_pre_oss))
        self.assertNotIn("1942-11-08",self.raw)

    def test_late_and_ambiguous_cards_do_not_become_pre_oss_roles(self):
        for k in ((362,28),(362,31),(362,34),(362,38),(362,39),(362,46)):
            self.assertFalse(self.roles(k))
        army,code=self.roles(PENETAR)
        self.assertEqual(("1942-12-08","temporal_relation_uncertain",False),
                         (army.start_date,army.pre_oss_temporal_basis,army.immediate_pre_oss))
        self.assertEqual(("unknown",None,"publish_qualified"),(code.relationship_type,code.organization_key,code.publication_status))

    def test_all_new_claims_are_cited(self):
        self.assertEqual(Counter(confirmed=1,high=3,medium=15),Counter(
            c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1330-")))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
