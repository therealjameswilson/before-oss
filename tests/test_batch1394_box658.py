"""Regression tests for Box 658 career and identity boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1394_box658_closeout import (
    CARDS, DATE, ELMO, KERMIT, OUT, QUENTIN, RONDEAU, ROOK, ROORBACH, ROOS,
)


class Box658Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [v for v in getattr(self.bundle,field) if v.person_id==self.ids[row]]

    def test_excludes_two_intervening_box_243_filings(self):
        self.assertEqual(set(self.ids),set(range(12,23))|set(range(25,31)))
        self.assertEqual(len(set(self.ids.values())),17)
        self.assertTrue(all(s.access_date==DATE for s in self.bundle.sources))

    def test_caltech_harvard_and_huntington_are_different_roles_not_immediate_claims(self):
        caltech,harvard,huntington=self.at("affiliations",KERMIT)
        self.assertEqual((caltech.key,caltech.start_date,caltech.end_date),("kermit-roosevelt-caltech","1939",None))
        self.assertEqual((harvard.organization_name_as_found,harvard.start_date,harvard.end_date),
                         ("Harvard University","1937","1939"))
        self.assertEqual(huntington.relationship_type,"professional_affiliation")
        self.assertIsNone(huntington.employer_name_status)
        self.assertTrue(all(not (r.immediate_pre_oss or r.last_civilian_pre_service) for r in (caltech,harvard,huntington)))
        conflict,=[c for c in self.at("claims",KERMIT) if c.publication_status=="conflicting"]
        self.assertEqual(conflict.claim_confidence,"conflicting")
        self.assertEqual(len(conflict.sources),2)

    def test_quentin_identifies_artillery_without_guessing_the_transfer(self):
        role,=self.at("affiliations",QUENTIN)
        self.assertEqual(role.organization_name_as_found,"33d Field Artillery")
        self.assertEqual(role.relationship_type,"military_assignment")
        self.assertEqual(role.city,"Fort Devens")
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)

    def test_roper_government_roles_do_not_inherit_private_firm_chronology(self):
        firm,opm,coi,off=self.at("affiliations",ELMO)
        self.assertEqual(firm.key,"elmo-roper-organization-b819")
        self.assertEqual(firm.relationship_type,"self_employment")
        self.assertEqual([a.relationship_type for a in (opm,coi,off)],["government_assignment"]*3)
        self.assertEqual(coi.role_title,"Deputy Coordinator")
        self.assertIn("Loan",off.role_title)
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in (firm,opm,coi,off)))

    def test_card_conflicts_and_roorbach_alternative_are_not_published_as_roles(self):
        for row in (RONDEAU,ROOK,ROORBACH,ROOS):
            with self.subTest(row=row):
                self.assertFalse(self.at("affiliations",row))
                lead,=self.at("claims",row)
                self.assertEqual(lead.publication_status,"withheld_low_confidence")
        for row in CARDS:
            assignment,category=self.at("affiliations",row)
            self.assertFalse(assignment.immediate_pre_oss)
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.employer_name_status)
