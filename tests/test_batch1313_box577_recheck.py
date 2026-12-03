"""Box 577: test the sequence, claim confidence and separate source filings."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1313_box577_recheck import CASES, OLD, OUT


class Box577ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def test_all_box_577_rows_only(self):
        self.assertEqual(set(range(9,43))-{27}|{44},self.attempts.keys())
        self.assertEqual(34,len(self.people))
        self.assertEqual({10,19,23,33,35,41,42},{r for r,v in CASES.items() if v[2]==OLD})
        self.assertTrue(all(p.next_action.startswith("Box 577, 230/86/38/01:") for p in self.people.values()))

    def test_only_supported_named_employment(self):
        auburn,state = self.roles(31)
        self.assertEqual(("Auburn Publishing Company","employment","named","high"),
                         (auburn.organization_name_as_found,auburn.relationship_type,auburn.employer_name_status,auburn.claim_confidence))
        self.assertEqual(("1919","1921","government_assignment"),(state.start_date,state.end_date,state.relationship_type))
        marines, = self.roles(25)
        self.assertEqual(("Company D, 1st Battalion, 23d Marines","1942","military_assignment"),
                         (marines.organization_name_as_found,marines.start_date,marines.relationship_type))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_reserve_components_and_civilian_categories(self):
        for r in (10,19,35,41):
            entry,category = self.roles(r)
            self.assertIn("Enlisted Reserve Corps",entry.role_title)
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.employer_name_status)
        self.assertEqual("student",self.roles(41)[1].relationship_type)
        self.assertEqual(1,len(self.roles(33)))  # No unsupported interpretation of code 993.
        self.assertEqual(Counter(high=3,medium=13),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(a.publication_status=="publish_qualified" and a.pre_oss_temporal_basis=="temporal_relation_uncertain"
                            for a in self.bundle.affiliations if a.claim_confidence=="medium"))

    def test_namesakes_and_ambiguous_filings_do_not_inherit_roles(self):
        for r in (11,14,16,22,24,28,29,37,40,44):
            self.assertFalse(self.roles(r))
        self.assertIn("corporal theresa orocchi",self.attempts[14].rejection_reasons.lower())
        self.assertIn("Box 578",self.attempts[28].rejection_reasons)
        self.assertIn("excluded",self.attempts[12].research_notes)
        self.assertIn("aka Edw",self.attempts[13].rejection_reasons)
