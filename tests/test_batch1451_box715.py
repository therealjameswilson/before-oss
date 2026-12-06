"""Check that this review does not convert archival clues into employers."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1451_box715_closeout import (
    CARDS, OUT, ROWS, SINGLAUB, SIODMAK, SIORIS, SIRAGUSA, SIRICO, roles,
)


class Batch1451Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_every_filing_has_one_review(self):
        self.assertEqual(len(ROWS), 23)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 23)
        self.assertEqual(len(CARDS), 10)

    def test_only_elstree_is_documented_studio_employment(self):
        elstree, commission, universal = roles(SIODMAK)
        self.assertEqual((elstree["kind"], elstree["start"]), ("employment", "1933"))
        self.assertEqual((commission["kind"], universal["kind"]), ("professional_affiliation",)*2)
        rko, = (a for a in self.bundle.affiliations if a.key=="siodmak-rko-b880")
        self.assertEqual((rko.start_date,rko.end_date), ("1942",None))
        self.assertEqual(rko.relationship_type,"professional_affiliation")
        self.assertFalse(any(a["immediate"] or a["last"] for a in roles(SIODMAK)))

    def test_siragusa_keeps_agencies_and_dates_but_not_an_assumed_transfer(self):
        fbn, = (a for a in self.bundle.affiliations if a.key=="siragusa-fbn-b880")
        ins, = (a for a in self.bundle.affiliations if a.key=="siragusa-ins-b880")
        self.assertTrue(fbn.last_civilian_pre_service)
        self.assertFalse(fbn.immediate_pre_oss)
        self.assertEqual((ins.start_date,ins.end_date,fbn.start_date,fbn.end_date), ("1935","1939","1939",None))
        self.assertEqual(roles(SIRAGUSA)[0]["kind"], "student")

    def test_singlaub_commission_and_study_are_separate(self):
        ucla, commission = roles(SINGLAUB)
        self.assertEqual((ucla["kind"],commission["kind"]), ("student","military_assignment"))
        regiment, = (a for a in self.bundle.affiliations if a.key=="john-singlaub-515th-pir")
        self.assertTrue(regiment.immediate_pre_oss)
        self.assertIsNone(regiment.end_date)

    def test_occupation_categories_do_not_supply_employers(self):
        _, stock = roles(SIORIS)
        self.assertEqual(ROWS[SIORIS][0], "Aristole J Sioris")
        self.assertEqual(stock["role"],"Stock and bond sales")
        self.assertIsNone(stock["org"])
        self.assertEqual(len(roles(SIRICO)),1)
        self.assertFalse(roles(10))  # Martin R Singer does not inherit Martin Singer's card.
