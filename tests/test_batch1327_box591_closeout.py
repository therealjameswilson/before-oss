"""Guard the Box 591 coverage, unresolved matches and date conflict."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1327_box591_closeout import CASES, MILES, OUT, PAVIA, WILLARD


class Box591CloseoutTests(unittest.TestCase):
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

    def test_routes_and_every_filing_gets_its_own_attempt(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(25,len(set(self.people.values())))
        self.assertEqual(Counter(requires_archival_review=15,needs_temporal_review=6,conflicting_sources=2,
                                 occupation_only_found=1,documented_prewar_employer_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_pavlovich_keeps_service_but_neither_disputed_date_as_fact(self):
        job,=self.roles(MILES)
        self.assertEqual(("miles-pavlovich-army-b740","confirmed","military_assignment",None,None,False),
                         (job.key,job.identity_confidence,job.relationship_type,job.start_date,job.end_date,job.immediate_pre_oss))
        claims=[c for c in self.bundle.claims if c.person_id==self.people[MILES]]
        self.assertEqual(Counter(confirmed=1,conflicting=2),Counter(c.claim_confidence for c in claims))
        competing=[c for c in claims if c.publication_status=="conflicting"]
        self.assertTrue(any("1938" in c.claim_text for c in competing))
        self.assertTrue(any("1941" in c.claim_text for c in competing))
        self.assertNotIn("interpreter",job.role_title)

    def test_index_variants_and_unlinked_candidates_do_not_become_jobs(self):
        for k in ((360,37),(361,2),(361,3),(361,6),(361,10),(361,11),(361,15)):
            self.assertFalse(self.roles(k))
        self.assertNotIn("1942-11-24",self.raw)
        self.assertNotIn("Natica Clews",self.raw)

    def test_occupation_groups_remain_qualified_and_unnamed(self):
        for k,t in ((PAVIA,"Barbers"),(WILLARD,"Salespersons"),((361,14),"Authors")):
            army,code=self.roles(k)
            self.assertFalse(army.immediate_pre_oss)
            self.assertEqual(("unknown",None,"medium","publish_qualified",False),
                             (code.relationship_type,code.organization_key,code.claim_confidence,
                              code.publication_status,code.last_civilian_pre_service))
            self.assertIn(t,code.role_title)
        army,=self.roles((361,12))
        self.assertEqual("military_assignment",army.relationship_type)

    def test_every_claim_is_cited_and_no_new_employer_is_created(self):
        self.assertEqual(Counter(high=2,medium=9,conflicting=2),
                         Counter(c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1327-")))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
        self.assertFalse(any(a.relationship_type=="employment" for a in self.bundle.affiliations))
