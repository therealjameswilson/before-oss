"""Verify directly represented dates and the withdrawal of unsupported predecessors."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1452_box716_closeout import (
    CARDS, OUT, ROWS, SELBY, SIAHOLM, SIVY, SKERPAN, SKGOLSVIK, SKINNARLAND,
    SKIRIOTIS, SKJOLSVIK, roles,
)


class Batch1452Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_every_box_filing_is_reviewed_without_merging_shared_fields(self):
        self.assertEqual(len(ROWS),37)
        self.assertEqual(len({r.person_id for r in self.bundle.research_attempts}),37)
        self.assertEqual(ROWS[SIAHOLM][0],"Victor J Siaholm")
        for row in (SKGOLSVIK,SKJOLSVIK):
            self.assertFalse(roles(row))
            self.assertEqual(ROWS[row][2],"conflicting")

    def test_french_army_intention_does_not_establish_service(self):
        lead, = (v for v in self.bundle.affiliations if v.key=="skarszynski-french-army-b881")
        self.assertFalse(lead.immediate_pre_oss)
        self.assertEqual(lead.publication_status,"withheld_low_confidence")
        self.assertIsNone(lead.end_date)

    def test_marvatn_work_did_not_precede_soe_enrolment(self):
        _, soe = roles(SKINNARLAND)
        self.assertEqual((soe["start"],soe["immediate"]),("1942-03",False))
        job, = (v for v in self.bundle.affiliations if v.key=="skinnarland-marvatn-b882")
        self.assertFalse(job.immediate_pre_oss)
        self.assertIsNone(job.end_date)
        self.assertEqual(job.publication_status,"publish_qualified")

    def test_skinner_earlier_employers_do_not_resolve_degree_year_or_last_job(self):
        canton,caltech,tempe = roles(SELBY)
        self.assertEqual((canton["kind"],caltech["kind"],tempe["kind"]),
                         ("employment","professional_affiliation","employment"))
        self.assertEqual(tempe["start"],"1932")
        self.assertFalse(any(v["immediate"] or v["last"] for v in roles(SELBY)))
        discrepancy, = (c for c in self.bundle.claims if c.key.endswith("selby-caltech-year"))
        self.assertEqual(discrepancy.publication_status,"conflicting")

    def test_occupational_codes_and_class_rosters_are_distinct_sources(self):
        army,code,school,orientation = roles(SIVY)
        self.assertEqual(CARDS[SIVY][2],"enlisted_reserve_corps")
        self.assertEqual(code["role"],"Beverage production occupations")
        self.assertIsNone(code["org"])
        self.assertEqual((school["kind"],orientation["kind"]),("student","military_assignment"))
        self.assertFalse(roles(SKIRIOTIS))
        review, = roles(SKERPAN)
        self.assertEqual(review["kind"],"professional_affiliation")
        self.assertIsNone(review["org"])

    def test_post_and_sun_are_not_interchangeable_employment_evidence(self):
        post, = (v for v in self.bundle.affiliations if v.key=="skidelsky-washington-post-b882")
        sun, = (v for v in self.bundle.affiliations if v.key=="skidelsky-new-york-sun-b882")
        self.assertEqual((post.relationship_type,sun.relationship_type),("employment","professional_affiliation"))
        self.assertEqual(post.identity_confidence,"probable")
        self.assertIsNone(post.end_date)
