"""Keep dated occupations, named theater affiliations, and separate filings distinct."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1576_box838_closeout import GROUPS, OUT, P, ROWS


class Box838EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {a.key:a for a in b.research_attempts}
        cls.people = {u.person_id:u for u in b.person_updates}
        cls.affiliations = {a.key:a for a in b.affiliations}
        cls.claims = {c.key:c for c in b.claims}

    def filing(self,page,row):
        return self.people[self.attempts[f"{P}p{page}-attempt-{row}"].person_id]

    def test_whole_box_and_both_pages_are_included(self):
        self.assertEqual(len(self.people),25)
        self.assertEqual(set(self.attempts),{f"{P}p{p}-attempt-{n}" for p,n in ROWS})
        self.assertEqual(self.attempts[P+"p505-attempt-1"].attempt_number,4)

    def test_both_sets_of_possible_duplicates_stay_separate(self):
        self.assertEqual(len({self.filing(p,n).person_id for p,n in GROUPS}),4)
        for (p,n),group in GROUPS.items():
            entry=self.filing(p,n)
            self.assertEqual(entry.possible_duplicate_group,group)
            self.assertEqual(entry.identity_status,"ambiguous")
            self.assertFalse(any(a.person_id==entry.person_id for a in self.affiliations.values()))

    def test_shared_army_record_is_not_a_career_assignment(self):
        entry=self.filing(504,41)
        self.assertEqual(entry.research_status,"conflicting_sources")
        self.assertFalse(any(a.person_id==entry.person_id for a in self.affiliations.values()))
        conflict=self.claims["jack-william-identity-conflict-b1014"]
        self.assertEqual(conflict.publication_status,"conflicting")
        self.assertIn("William A. Jack",conflict.claim_text)

    def test_theater_performances_are_not_contracts(self):
        entry=self.filing(504,35)
        records=[a for a in self.affiliations.values() if a.person_id==entry.person_id]
        self.assertEqual(len(records),5)
        self.assertTrue(all(a.relationship_type=="professional_affiliation" for a in records))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service and a.end_date is None for a in records))
        self.assertEqual(
            {a.organization_name_as_found for a in records if a.organization_key},
            {"Theater an der Wien","Metropoltheater, Berlin","Casa Mañana, New York"},
        )

    def test_student_status_does_not_acquire_school_or_departure_date(self):
        student=self.affiliations["charles-h-williams-army-occupation-row3-b1015"]
        self.assertEqual(student.relationship_type,"student")
        self.assertIsNone(student.organization_key)
        self.assertIsNone(student.end_date)
        self.assertEqual(student.pre_oss_temporal_basis,"temporal_relation_uncertain")
