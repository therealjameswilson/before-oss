"""Box 624 source boundaries, civilian and military sequence, and identity conflict handling."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1360_box624_closeout import (
    ARMY, CASES, EARLY_ENTRIES, GEORGE, OUT, PEP1, PEP2, PETER, PUCCINI, UDOM,
)


class Box624Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[-1]):a.person_id
                    for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_both_printed_puleo_rows_and_full_box_coverage(self):
        self.assertEqual({*range(37922,37947),38001,38002},set(self.people))
        self.assertEqual(set(CASES),set(self.people))
        self.assertEqual(27,len(set(self.people.values())))
        self.assertEqual(Counter(confirmed=3,high=7,medium=22,conflicting=2),
                         Counter(c.claim_confidence for c in self.bundle.claims))

    def test_only_matched_puleo_gets_army_and_police_sequence(self):
        self.assertFalse(self.roles(PEP2))
        immediate,=[a for a in self.roles(PEP1) if a.immediate_pre_oss]
        last,=[a for a in self.roles(PEP1) if a.last_civilian_pre_service]
        self.assertEqual(("military_assignment","1942-12-03","1943-01-25"),
                         (immediate.relationship_type,immediate.start_date,immediate.end_date))
        self.assertEqual(("employment","Patrolman","confirmed"),
                         (last.relationship_type,last.role_title,last.claim_confidence))
        self.assertIsNone(last.end_date)
        self.assertEqual(2,sum(a.relationship_type=="student" for a in self.roles(PEP1)))
        first=next(c for c in self.bundle.claims if c.key=="identity-peppino-puleo-row1-b780")
        second=next(c for c in self.bundle.claims if c.key=="identity-peppino-puleo-row2-b780")
        self.assertEqual(("confirmed","medium"),(first.claim_confidence,second.claim_confidence))
        self.assertEqual("context_only",second.sources[-1].support_type)

    def test_puccinelli_holds_civilian_office_not_assumed_direct_to_oss(self):
        civil,=[a for a in self.roles(PUCCINI) if a.last_civilian_pre_service]
        self.assertEqual(("government_assignment","Elected district attorney"),
                         (civil.relationship_type,civil.role_title))
        self.assertFalse(civil.immediate_pre_oss)
        self.assertIsNone(civil.end_date)
        self.assertIn("not an exact",civil.date_precision)

    def test_occupational_codes_do_not_become_employers_or_disputed_claims(self):
        for r,(_,day,code,label,_) in ARMY.items():
            entry,category,*_=self.roles(r)
            self.assertEqual(day,entry.start_date)
            self.assertEqual("documented_prewar" if r in EARLY_ENTRIES else "temporal_relation_uncertain",
                             entry.pre_oss_temporal_basis)
            self.assertIsNone(category.organization_key)
            self.assertIn(label,category.role_title)
        for r in (GEORGE,PETER):
            self.assertFalse(self.roles(r))
            claim,=[c for c in self.bundle.claims if c.person_id==self.people[r]]
            self.assertEqual(("identity","conflicting"),(claim.claim_type,claim.publication_status))

    def test_1942_student_observation_is_not_end_of_attendance(self):
        miami,=self.roles(UDOM)
        self.assertEqual(("student","Miami University"),(miami.relationship_type,miami.organization_name_as_found))
        self.assertIsNone(miami.end_date)
        self.assertIn("October 1942",miami.date_precision)
