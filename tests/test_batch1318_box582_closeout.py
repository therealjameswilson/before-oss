"""Audit Box 582 coverage and protect documentary scope in the public projection."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1318_box582_closeout import HAZEL,KUSA,OUT,PALOSKY,PREVIOUS,SOTO,THEO_D,box_of


class Box582CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={}
        for a in cls.bundle.research_attempts:
            _,page,_,row=a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)]=a
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[k].person_id]

    def test_closes_box_582_without_replaying_old_reviews(self):
        full=set(range(35526,35547))|set(range(35601,35612))
        older=full&PREVIOUS.keys()
        current={k for k in self.attempts if box_of(k)==582}
        self.assertFalse(older&current)
        self.assertEqual(full,older|current)
        self.assertEqual((20,28,28),(len(current),len(self.attempts),len(self.updates)))

    def test_hazel_degree_is_not_employment_or_proven_recruitment_date(self):
        study,=self.roles(HAZEL)
        self.assertEqual(("student","1944-07-03","temporal_relation_uncertain","publish_qualified"),
                         (study.relationship_type,study.end_date,study.pre_oss_temporal_basis,study.publication_status))
        self.assertFalse(study.immediate_pre_oss)
        self.assertIsNone(study.employer_name_status)
        self.assertFalse(any("Museum" in (a.organization_name_as_found or "") for a in self.bundle.affiliations))

    def test_earlier_palosky_regiment_and_civilian_work_stay_qualified(self):
        regiment,coal=self.roles(PALOSKY)
        self.assertEqual(("12th Infantry","military_assignment","probable","medium",False),
                         (regiment.organization_name_as_found,regiment.relationship_type,regiment.identity_confidence,
                          regiment.claim_confidence,regiment.immediate_pre_oss))
        self.assertEqual(("unknown",None,False),(coal.relationship_type,coal.organization_key,coal.last_civilian_pre_service))
        self.assertFalse(self.roles(THEO_D))

    def test_greek_army_role_does_not_merge_nearby_panos(self):
        greek=[a for a in self.roles(SOTO) if a.organization_name_as_found=="Greek Army"]
        self.assertEqual(1,len(greek))
        self.assertEqual(("1935","1937","medium"),(greek[0].start_date,greek[0].end_date,greek[0].claim_confidence))
        self.assertNotEqual(self.attempts[SOTO].person_id,self.attempts[35619].person_id)
        self.assertFalse(any(a.organization_name_as_found=="Greek Army" for a in self.roles(35619)))

    def test_existing_penn_student_record_is_not_repeated(self):
        army,=self.roles(KUSA)
        self.assertEqual(("1943-02-11","military_assignment"),(army.start_date,army.relationship_type))
        self.assertEqual(Counter(high=3,medium=13),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertFalse(any(a.relationship_type in {"employment","self_employment"} for a in self.bundle.affiliations))

    def test_exact_codebook_label_amends_the_original_claim_key(self):
        corrected,=[a for a in self.bundle.affiliations if a.key=="b1317-p355-39-2"]
        self.assertEqual("Textile weavers (Army civilian category)",corrected.role_title)
        self.assertNotIn(corrected.person_id,self.updates)
        self.assertEqual(corrected.role_title,self.roles(35612)[1].role_title)
