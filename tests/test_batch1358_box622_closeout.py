"""Evidence and chronology boundaries for the Box 622 checkpoint."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1358_box622_closeout import (
    ARMY, CASES, ERC, FRENCH, OUT, PROFANT, PROPES, PROROK, PROSER,
)


class Box622Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_scope_includes_only_one_row_from_page_379(self):
        self.assertEqual({*range(37825,37847),37901},set(self.people))
        self.assertEqual(23,len(set(self.people.values())))
        self.assertEqual(set(CASES),set(self.people))
        self.assertEqual(Counter(high=2,medium=22),Counter(c.claim_confidence for c in self.bundle.claims))

    def test_exact_army_receipts_have_no_named_employer_or_assumed_active_service(self):
        for r,(_,day,code,label,_,layout) in ARMY.items():
            if r==PROPES:
                self.assertEqual([],self.roles(r))
                continue
            entry,category=self.roles(r)
            self.assertEqual(day,entry.start_date)
            self.assertEqual(layout==ERC,"Enlisted Reserve Corps" in entry.role_title)
            self.assertEqual("student" if code=="992" else "unknown",category.relationship_type)
            self.assertIn(label,category.role_title)
            self.assertIsNone(category.organization_key)
            self.assertTrue(all(a.pre_oss_temporal_basis=="temporal_relation_uncertain" for a in self.roles(r)))

    def test_prorok_army_evidence_is_enlisted_only(self):
        self.assertNotEqual(self.people[PROROK],self.people[FRENCH])
        self.assertEqual(2,len(self.roles(PROROK)))
        self.assertFalse(self.roles(FRENCH))

    def test_profants_work_education_and_wartime_roles_are_separate(self):
        roles=self.roles(PROFANT)
        self.assertEqual(Counter(self_employment=1,student=2,unknown=1,military_assignment=2),
                         Counter(a.relationship_type for a in roles))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
        self.assertEqual({"armée britannique","Belgian Army"},
                         {a.organization_name_as_found for a in roles if a.relationship_type=="military_assignment"})
        identity,= [c for c in self.bundle.claims if c.claim_type=="identity"]
        self.assertIn("March 1945",identity.temporal_assessment)
        self.assertIn("oss-labor",",".join(s.source_key for s in identity.sources))

    def test_proser_wbal_is_neither_payroll_employment_nor_resolved_identity(self):
        role,=self.roles(PROSER)
        self.assertEqual(("professional_affiliation","probable","medium","publish_qualified"),
                         (role.relationship_type,role.identity_confidence,role.claim_confidence,role.publication_status))
        self.assertIsNone(role.start_date)
        self.assertIsNone(role.end_date)
