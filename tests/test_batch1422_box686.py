"""Test Box 686 evidence boundaries and revisions to over-specific handoffs."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1422_box686_closeout import CARDS, CODES, DECISIONS, ELWOOD_ID, OUT, ROWS, review_rows, roles


class Batch1422Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_discontiguous_printed_rows_and_one_elwood_entity(self):
        self.assertEqual(set(ROWS),{(412,17),(413,46)}|{(414,r) for r in range(1,28)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),29)
        elwood,=(a for a in self.bundle.research_attempts if a.person_id==ELWOOD_ID)
        self.assertIn("Elwood L Schexnayder",elwood.query_text)
        self.assertFalse(roles(412,17))

    def test_occupation_decoder_and_postwar_card(self):
        self.assertEqual((len(CARDS),len(CODES)),(13,11))
        self.assertEqual(CODES[(414,5)],(171,"File clerks"))
        self.assertFalse(roles(414,19))
        self.assertEqual(roles(414,14)[0]["role"],"Enlisted Reserve Corps intake")
        for pos in CODES:
            army,category,*_=roles(*pos)
            self.assertFalse(army["immediate"])
            self.assertEqual((category["org"],category["kind"],category["grade"]),(None,"unknown","medium"))
            self.assertFalse(category["last"])

    def test_education_and_earlier_job_do_not_become_final_employer(self):
        library,school=roles(414,10)
        self.assertEqual((library["kind"],library["org"],library["field"]),("employment",None,"unnamed"))
        self.assertEqual(school["kind"],"student")
        self.assertIn("associate decisions editor",school["role"])
        law,=(a for a in self.bundle.affiliations if a.key=="john-schoemer-townley-b848")
        self.assertFalse(law.immediate_pre_oss or law.last_civilian_pre_service)
        with DECISIONS.open(encoding="utf-8",newline="") as file:
            self.assertEqual([tuple(row) for row in list(csv.reader(file))[1:]],review_rows())

    def test_scholtz_business_and_intervening_circumstances(self):
        rail,internment=roles(414,27)
        business,=(a for a in self.bundle.affiliations if a.key=="herman-scholtz-iec-b849")
        self.assertEqual((business.role_title,business.relationship_type),("Founder and manager","self_employment"))
        self.assertIsNone(business.end_date)
        self.assertTrue(business.last_civilian_pre_service)
        self.assertFalse(business.immediate_pre_oss)
        self.assertEqual((rail["org"],internment["org"]),(None,None))
        self.assertFalse(rail["immediate"] or internment["immediate"])

    def test_quartermaster_service_not_merged_with_oss_duty(self):
        quarter,=(a for a in self.bundle.affiliations if a.key=="richard-schoenberger-quartermaster-b848")
        self.assertEqual(quarter.role_title,"Quartermaster Corps serviceman")
        self.assertFalse(quarter.immediate_pre_oss)
        self.assertEqual(quarter.pre_oss_temporal_basis,"temporal_relation_uncertain")
