from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1294_box558_recheck import (
    CARDS, CASES, LETTER, LSE_ID, NEUMANN_ID, NEWMANN, NEWTON, OUT, PAIR, WILLIAM,
)


class Box558ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def pid(self,row):
        return self.attempts[row].person_id

    def test_review_population_and_retrieval_routes(self):
        self.assertEqual(CARDS.keys() | CASES.keys() | {40},self.attempts.keys())
        self.assertEqual(
            Counter(requires_archival_review=8,needs_identity_review=4,occupation_only_found=3,
                    verified_employer_found=1),
            Counter(p.research_status for p in self.people.values()),
        )
        self.assertIn("Rows 27 and 28",self.people[self.pid(WILLIAM)].identity_evidence)
        self.assertIn("230/86/37/04",self.people[self.pid(NEWTON)].next_action)
        self.assertTrue(all(a.attempt_number==3 for a in self.attempts.values()))
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))

    def test_possible_duplicate_link_does_not_copy_scholars_affiliations(self):
        self.assertEqual(NEUMANN_ID,self.pid(40))
        self.assertNotEqual(self.pid(NEWMANN),NEUMANN_ID)
        self.assertEqual({self.pid(NEWMANN),NEUMANN_ID},
                         {p.person_id for p in self.people.values() if p.possible_duplicate_group==PAIR})
        self.assertEqual("ambiguous",self.people[self.pid(NEWMANN)].identity_status)
        self.assertFalse(any(a.person_id==self.pid(NEWMANN) for a in self.bundle.affiliations))

    def test_municipal_role_education_and_card_categories_are_not_employment(self):
        roles={a.role_title:a for a in self.bundle.affiliations if a.person_id==NEUMANN_ID}
        self.assertEqual({"Forum leader","Doctoral student","Lecturer"},roles.keys())
        self.assertEqual("professional_affiliation",roles["Forum leader"].relationship_type)
        self.assertIn("March 11, 1937",roles["Forum leader"].date_precision)
        self.assertIsNone(roles["Forum leader"].start_date)
        self.assertEqual("student",roles["Doctoral student"].relationship_type)
        orgs = {o.key:o for o in self.bundle.organizations}
        self.assertEqual(LSE_ID,orgs[roles["Doctoral student"].organization_key].organization_id)
        claim, = [c for c in self.bundle.claims if c.affiliation_key==roles["Forum leader"].key]
        urls = {s.key:s.stable_url for s in self.bundle.sources}
        self.assertEqual({LETTER},{urls[s.source_key] for s in claim.sources if s.support_type=="supports"})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            and a.relationship_type not in {"employment","self_employment"}
                            for a in self.bundle.affiliations))
        cards=[a for a in self.bundle.affiliations if a.person_id!=NEUMANN_ID]
        self.assertEqual(Counter(student=2,unknown=1),Counter(a.relationship_type for a in cards))
        self.assertTrue(all(a.organization_key is None and a.pre_oss_temporal_basis=="temporal_relation_uncertain"
                            for a in cards))
