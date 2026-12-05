"""Regression tests for Box 634 identity, occupation and sequencing safeguards."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1370_box634_closeout import (
    ARMY, CASES, CONFLICT_HITS, OUT, RATHBUN, RAVENEL, RAWSKI, RAZRAN, READ,
)


class Box634Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={100*int(a.key.split("-")[2])+int(a.key.rsplit("-",1)[1]):a.person_id
                 for a in cls.b.research_attempts}

    def for_row(self, field, k):
        return [d for d in getattr(self.b,field) if d.person_id==self.ids[k]]

    def test_both_pages_and_protected_conflicts(self):
        self.assertEqual(set(CASES),set(range(38433,38447))|set(range(38501,38531)))
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),44)
        for k in CONFLICT_HITS:
            self.assertFalse(self.for_row("affiliations",k))
            u,=self.for_row("person_updates",k)
            self.assertEqual(u.identity_status,"conflicting")

    def test_distinguishes_concurrent_paid_roles_from_last_civilian(self):
        roles={a.organization_name_as_found:a for a in self.for_row("affiliations",READ)}
        self.assertEqual(roles["American Historical Association"].relationship_type,"employment")
        self.assertEqual(roles["American Historical Association"].end_date,"1941")
        penn=roles["University of Pennsylvania"]
        self.assertEqual(penn.start_date,"1934")
        self.assertIsNone(penn.end_date)
        self.assertFalse(any(a.last_civilian_pre_service or a.immediate_pre_oss for a in roles.values()))
        self.assertEqual(len(roles),4)

    def test_corrects_without_adding_duplicate_public_queens_claim(self):
        queens,=[a for a in self.for_row("affiliations",RAZRAN) if a.organization_name_as_found=="Queens College"]
        self.assertEqual(queens.pre_oss_temporal_basis,"documented_prewar")
        self.assertFalse(queens.immediate_pre_oss or queens.last_civilian_pre_service)
        cs=[c for c in self.for_row("claims",RAZRAN) if c.affiliation_key==queens.key]
        self.assertEqual({c.publication_status for c in cs},{"published","rejected"})
        self.assertTrue(all(c.claim_type=="other_pre_oss_affiliation" for c in cs))

    def test_education_reserve_roster_and_conscription_are_not_employment(self):
        student,=self.for_row("affiliations",RATHBUN)
        club,=self.for_row("affiliations",RAVENEL)
        conscript,=self.for_row("affiliations",RAWSKI)
        self.assertEqual(student.relationship_type,"student")
        self.assertEqual(club.relationship_type,"professional_affiliation")
        self.assertEqual((conscript.relationship_type,conscript.claim_confidence,conscript.publication_status),
                         ("military_assignment","medium","publish_qualified"))
        self.assertIn("compulsory",conscript.research_notes)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in (student,club,conscript)))

    def test_army_category_does_not_name_a_school_or_employer(self):
        for k,(day,_,label,_) in ARMY.items():
            a=self.for_row("affiliations",k)
            military,=[r for r in a if r.relationship_type=="military_assignment"]
            self.assertEqual(military.start_date,day)
            cats=[r for r in a if r.relationship_type!="military_assignment"]
            self.assertEqual(len(cats),int(label is not None))
            self.assertTrue(all(r.organization_name_as_found is None for r in cats))
            self.assertTrue(all(not r.immediate_pre_oss and not r.last_civilian_pre_service for r in a))
        self.assertEqual(len(self.for_row("affiliations",38529)),1)
