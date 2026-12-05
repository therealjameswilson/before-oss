"""Box 629 publication boundaries for named employers and protected-field leads."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1365_box629_closeout import (
    ARMY, CASES, OUT, RABASSA, RACUSIN, RADAJ,
)


class Box629Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self,member,row):
        return [obj for obj in getattr(self.bundle,member) if obj.person_id==self.ids[row]]

    def test_cohort_preserves_adjacent_row_as_linked_context_only(self):
        self.assertEqual(set(CASES),set(range(6,24)))
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),18)
        self.assertEqual(len(self.bundle.person_updates),18)

    def test_rabassa_attendance_reserve_date_and_degree_are_distinct(self):
        affs=self.at("affiliations",RABASSA)
        student,=[a for a in affs if a.relationship_type=="student"]
        army,=[a for a in affs if a.relationship_type=="military_assignment"]
        code,=[a for a in affs if a.relationship_type=="unknown"]
        self.assertIsNone(student.end_date)
        self.assertIsNone(army.occupation)
        self.assertEqual(army.start_date,"1942")
        self.assertIn("5 August",army.date_precision)
        self.assertIn("activation unknown",army.date_precision)
        self.assertEqual(army.pre_oss_temporal_basis,"probable_immediate")
        self.assertIsNone(code.organization_key)
        degree=next(c for c in self.at("claims",RABASSA) if c.key=="student-dartmouth-gregory-l-rabassa-b784")
        self.assertIn("April 1945",degree.claim_text)

    def test_racusin_has_no_inferred_school_employer_or_direct_transfer(self):
        roles=self.at("affiliations",RACUSIN)
        teacher,=[a for a in roles if a.relationship_type=="employment"]
        self.assertTrue(teacher.last_civilian_pre_service)
        self.assertEqual((teacher.organization_key,teacher.employer_name_status,teacher.claim_confidence),(None,"unnamed","medium"))
        self.assertEqual(len([a for a in roles if a.relationship_type=="student"]),1)
        self.assertEqual(len([a for a in roles if a.relationship_type=="military_assignment"]),2)
        self.assertFalse(any(a.immediate_pre_oss for a in roles))

    def test_uncorroborated_radaszewski_spelling_is_not_treated_as_spacing_only(self):
        self.assertFalse(self.at("affiliations",RADAJ))
        claim,=self.at("claims",RADAJ)
        self.assertEqual(claim.key,"identity-john-m-radaszewski-b784")
        self.assertIn("missing W",claim.identity_match_assessment)
        self.assertIsNone(claim.evidence_excerpt)
        self.assertTrue(self.at("person_updates",RADAJ)[0].manual_review_required)

    def test_enlistment_and_occupation_are_not_employers(self):
        for row in set(ARMY)-{RABASSA}:
            with self.subTest(row=row):
                service,=[a for a in self.at("affiliations",row) if a.relationship_type=="military_assignment"]
                category,=[a for a in self.at("affiliations",row) if a.relationship_type!="military_assignment"]
                self.assertEqual((service.start_date,service.claim_confidence),(ARMY[row][0],"medium"))
                self.assertFalse(service.immediate_pre_oss)
                self.assertIsNone(category.organization_key)
