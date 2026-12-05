"""Check Box 640's distinctions between employment, schooling and military service."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1376_box640_closeout import (
    ALFRED, ARMY, OUT, RENTSE, RENTZ, REPP, REXFORD, REXROAD, ROWS,
)


class Box640Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.by_row={100*int(x.key.split("-")[2])+int(x.key.rsplit("-",1)[1]):x.person_id
                    for x in cls.bundle.research_attempts}

    def at(self,field,row):
        return [r for r in getattr(self.bundle,field) if r.person_id==self.by_row[row]]

    def test_exact_source_scope_and_conflicting_cards(self):
        self.assertEqual(set(ROWS),set(range(38835,38847))|set(range(38901,38931)))
        self.assertEqual(set(self.by_row),set(ROWS))
        self.assertEqual(len(set(self.by_row.values())),42)
        for row in (38901,38910,38912):
            self.assertFalse(self.at("affiliations",row))
            self.assertEqual(self.at("person_updates",row)[0].research_status,"conflicting_sources")

    def test_reppenhagen_earlier_curtiss_and_immediate_drew_field(self):
        work,school,marine,drew=self.at("affiliations",REPP)
        self.assertEqual((work.organization_name_as_found,work.role_title,work.claim_confidence),
                         ("Curtiss Aircraft","Inspector, then riveter","high"))
        self.assertTrue(work.last_civilian_pre_service)
        self.assertFalse(work.immediate_pre_oss)
        self.assertEqual((school.relationship_type,school.end_date),("student","1940"))
        self.assertIn("not a commission",marine.role_title)
        self.assertTrue(drew.immediate_pre_oss)
        self.assertFalse(drew.last_civilian_pre_service)
        self.assertEqual(drew.organization_name_as_found,"Drew Field")
        self.assertIn("after the war", self.at("research_attempts",REPP)[0].research_notes)

    def test_rentse_appointment_amended_without_committing_to_disputed_year(self):
        earlier,ministry,manager,british,kelantan=self.at("affiliations",RENTSE)
        self.assertEqual((kelantan.key,kelantan.start_date,kelantan.role_title),
                         ("anker-rentse-kelantan-government-b797","1933","Irrigation Officer"))
        self.assertTrue(kelantan.last_civilian_pre_service)
        self.assertFalse(kelantan.immediate_pre_oss)
        self.assertEqual((ministry.start_date,ministry.end_date),("1922","1927"))
        self.assertEqual((earlier.start_date,earlier.end_date),(None,None))
        self.assertIn("1924",earlier.research_notes)
        self.assertEqual(manager.employer_name_status,"unnamed")
        self.assertFalse(british.immediate_pre_oss)

    def test_rentz_year_teaching_not_residence_and_no_postwar_oil(self):
        school,study,coi=self.at("affiliations",RENTZ)
        self.assertEqual(school.organization_name_as_found,"North Syria School for Boys")
        self.assertEqual(school.publication_status,"publish_qualified")
        self.assertIn("One teaching year",school.date_precision)
        self.assertFalse(school.last_civilian_pre_service)
        self.assertEqual(study.relationship_type,"student")
        self.assertTrue(coi.immediate_pre_oss)
        self.assertEqual(coi.claim_confidence,"medium")
        self.assertFalse(any("aramco" in (a.organization_name_as_found or "").lower() for a in (school,study,coi)))

    def test_rexroad_student_reporting_and_reutershan_short_duties(self):
        college,summer,press=self.at("affiliations",REXROAD)
        self.assertEqual(college.relationship_type,"student")
        self.assertEqual(summer.employer_name_status,"unnamed")
        self.assertEqual(press.relationship_type,"professional_affiliation")
        enrolled,=[o for o in self.bundle.organizations if o.key==college.organization_key]
        self.assertEqual(enrolled.historical_name,"Glenville State Teachers College")
        self.assertEqual(len(self.at("affiliations",ALFRED)),3)
        self.assertTrue(all(not x.immediate_pre_oss for x in self.at("affiliations",ALFRED)))

    def test_army_dates_and_no_names_from_occupational_codes(self):
        for row in ARMY.keys()-{REPP}:
            military,*categories=self.at("affiliations",row)
            self.assertTrue("1940-01-01" < military.start_date < "1945-01-01")
            self.assertFalse(military.immediate_pre_oss)
            self.assertTrue(all(x.organization_name_as_found is None for x in categories))
        self.assertIn("activation unknown", self.at("affiliations",REXFORD)[0].role_title)
