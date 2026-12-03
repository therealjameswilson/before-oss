"""Guard Box 592 evidence, project credits, and recruitment chronology."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1328_box592_closeout import AMOS, CASES, NORMAN, OUT


class Box592CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def test_all_filings_distinct_and_reviewed(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(25,len(set(self.people.values())))
        self.assertEqual(Counter(requires_archival_review=15,needs_temporal_review=8,
                                 needs_identity_review=1,verified_employer_found=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_norman_yale_employment_retained_without_inferred_end_or_immediacy(self):
        first,second,yale=self.roles(NORMAN)
        self.assertEqual(("norman-pearson-yale-english","employment","1941",None,True,False),
                         (yale.key,yale.relationship_type,yale.start_date,yale.end_date,
                          yale.last_civilian_pre_service,yale.immediate_pre_oss))
        self.assertEqual("Instructor in English",yale.role_title)
        self.assertEqual({"The Modern Library","Oxford University Press"},
                         {first.organization_name_as_found,second.organization_name_as_found})
        self.assertTrue(all(a.relationship_type=="professional_affiliation" and not a.last_civilian_pre_service
                            and not a.immediate_pre_oss and a.start_date is None for a in (first,second)))
        immediate=next(c for c in self.bundle.claims if c.key=="immediate-norman-pearson-yale")
        self.assertEqual(("medium","publish_qualified"),(immediate.claim_confidence,immediate.publication_status))
        self.assertIn("different events",immediate.temporal_assessment)

    def test_occupation_groups_never_name_an_employer(self):
        for k in (16,17,19,23,24,26,32,36):
            military,coded=self.roles(k)
            self.assertEqual(("military_assignment",False),(military.relationship_type,military.immediate_pre_oss))
            self.assertEqual(("unknown",None,"medium","publish_qualified",False),
                             (coded.relationship_type,coded.organization_key,coded.claim_confidence,
                              coded.publication_status,coded.last_civilian_pre_service))
        self.assertEqual("temporal_relation_uncertain",self.roles(26)[0].pre_oss_temporal_basis)

    def test_unlinked_military_and_civilian_candidates_remain_unpublished(self):
        self.assertFalse(any(self.roles(k) for k in (18,20,28,AMOS,35,37,38,39)))
        amos=next(u for u in self.bundle.person_updates if u.person_id==self.people[AMOS])
        self.assertEqual("probable",amos.identity_status)
        self.assertTrue(all(c.sources for c in self.bundle.claims))
        self.assertEqual(Counter(high=3,medium=15),Counter(
            c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1328-")))
