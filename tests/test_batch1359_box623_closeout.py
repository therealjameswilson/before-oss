"""Box 623 evidence, identities, and the Prunier date corrections."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1359_box623_closeout import ALICE, ARMY, CHARLES, HENRY, KNOX, OUT, PALMIRO, VIRGINIA


class Box623Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,r):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[r]]

    def test_scope_and_review_counts(self):
        self.assertEqual(set(range(2,22)),set(self.people))
        self.assertEqual(20,len(set(self.people.values())))
        self.assertEqual(27,len(self.bundle.claims))
        self.assertEqual(25,len(self.bundle.affiliations))

    def test_alice_has_exact_grade_identity_but_no_invented_direct_transfer(self):
        roles=self.roles(ALICE)
        self.assertEqual(Counter(employment=1,student=3),Counter(r.relationship_type for r in roles))
        job,=[r for r in roles if r.relationship_type=="employment"]
        self.assertEqual(("Walter Lantz Studios","1942","high","confirmed"),
                         (job.organization_name_as_found,job.start_date,job.claim_confidence,job.identity_confidence))
        self.assertIsNone(job.end_date)
        self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in roles))
        identity,=[c for c in self.bundle.claims if c.person_id==self.people[ALICE] and c.claim_type=="identity"]
        self.assertIn("SP-8",identity.claim_text)

    def test_prunier_date_corrections_keep_stable_keys(self):
        roles=self.roles(HENRY)
        by_key={r.key:r for r in roles}
        for k in ("henry-prunier-assumption-b778","henry-prunier-us-army-b778"):
            self.assertIsNone(by_key[k].end_date)
        self.assertEqual([by_key["henry-prunier-us-army-b778"]],[r for r in roles if r.immediate_pre_oss])
        rs,=[r for r in roles if r.role_title=="Enlisted Reserve Corps record"]
        self.assertEqual("1942-08-24",rs.start_date)
        b,=[r for r in roles if r.organization_name_as_found=="University of California, Berkeley"]
        self.assertEqual(("student","1944"),(b.relationship_type,b.end_date))
        self.assertFalse(any(r.relationship_type=="employment" for r in roles))

    def test_army_occupational_categories_are_not_employers(self):
        for r,(_,day,code,label,_,layout) in ARMY.items():
            entry,category,*_=self.roles(r)
            self.assertEqual(day,entry.start_date)
            self.assertIn(label,category.role_title)
            self.assertIsNone(category.organization_key)
            self.assertEqual("unknown",category.relationship_type)
        navy,=self.roles(CHARLES)
        self.assertEqual("temporal_relation_uncertain",navy.pre_oss_temporal_basis)
        self.assertNotEqual(self.people[CHARLES],self.people[PALMIRO])

    def test_other_roles_do_not_conflate_education_and_employment(self):
        self.assertEqual(Counter(military_assignment=2,student=2),Counter(r.relationship_type for r in self.roles(KNOX)))
        self.assertEqual([],self.roles(VIRGINIA))
        link,=[c for c in self.bundle.claims if c.person_id==self.people[VIRGINIA]]
        self.assertEqual("identity",link.claim_type)
        self.assertIn("Ceylon",link.claim_text)
