"""Verify Box 576’s employment, chronology, and protected-reference boundaries."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1312_box576_recheck import (
    CASES, CLIFFORD, DAVID, JOHN, LIBERIO, OLD, ORGERON, ORKOULAS, ORLAN,
    ORMOS, ORNSTEIN, OROS, OUT, THERESA,
)


class Box576ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={}
        for a in cls.bundle.research_attempts:
            _,page,_,row=a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)]=a
        cls.people={p.person_id:p for p in cls.bundle.person_updates}
        cls.orgs={o.key:o for o in cls.bundle.organizations}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[row].person_id]

    def test_all_original_locators_and_queue_subset(self):
        self.assertEqual(set(range(35129,35147)) | set(range(35201,35209)),self.attempts.keys())
        self.assertEqual(26,len(self.people))
        self.assertEqual(5,sum(c[2]==OLD for c in CASES.values()))
        self.assertTrue(all(p.next_action.startswith("Box 576, 230/86/38/01:") for p in self.people.values()))

    def test_confirmed_earlier_work_does_not_replace_later_work(self):
        wisconsin,=self.roles(ORNSTEIN)
        self.assertEqual(("University of Wisconsin","employment","named","confirmed"),
                         (wisconsin.organization_name_as_found,wisconsin.relationship_type,
                          wisconsin.employer_name_status,wisconsin.claim_confidence))
        self.assertIn("1939",wisconsin.date_precision)
        self.assertFalse(wisconsin.immediate_pre_oss or wisconsin.last_civilian_pre_service)
        army,=self.roles(CLIFFORD)
        self.assertEqual(("1940-10","documented_prewar","confirmed"),
                         (army.start_date,army.pre_oss_temporal_basis,army.claim_confidence))
        self.assertFalse(army.immediate_pre_oss)
        self.assertEqual("confirmed",self.people[self.attempts[ORLAN].person_id].identity_status)
        self.assertFalse(self.roles(ORLAN))  # The previously documented Signal Corps and radio history remains intact.

    def test_qualified_affiliations_remain_qualified(self):
        paramount,=self.roles(ORMOS)
        unit,=self.roles(ORKOULAS)
        wac,=self.roles(THERESA)
        self.assertEqual(("employment","probable","medium"),(paramount.relationship_type,paramount.identity_confidence,paramount.claim_confidence))
        self.assertEqual("Paramount Pictures",self.orgs[paramount.organization_key].canonical_name)
        self.assertEqual(("military_assignment","medium","probable_immediate"),
                         (unit.relationship_type,unit.claim_confidence,unit.pre_oss_temporal_basis))
        self.assertIn("also AS",self.attempts[ORKOULAS].rejection_reasons)
        self.assertIn("Box 577",self.attempts[THERESA].rejection_reasons)
        self.assertEqual(("748th WAC Post Headquarters Company","conflicting","temporal_relation_uncertain"),
                         (wac.organization_name_as_found,wac.identity_confidence,wac.pre_oss_temporal_basis))
        self.assertFalse(wac.immediate_pre_oss)
        self.assertTrue(all(a.publication_status=="publish_qualified" for a in (paramount,unit,wac)))

    def test_coded_occupations_and_name_conflicts_do_not_create_employers(self):
        self.assertFalse(self.roles(LIBERIO))
        self.assertFalse(self.roles(JOHN))
        for row in (ORGERON,DAVID):
            entry,category=self.roles(row)
            self.assertFalse(entry.immediate_pre_oss)
            self.assertIsNone(category.organization_key)
            self.assertIn("Farm hands",category.role_title)
        entry,=self.roles(OROS)
        self.assertEqual(("1942-06-05","military_assignment","high"),
                         (entry.start_date,entry.relationship_type,entry.claim_confidence))
        self.assertEqual(Counter(confirmed=2,high=2,medium=10),Counter(c.claim_confidence for c in self.bundle.claims))
