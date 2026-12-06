"""Ensure Box 661 preserves careers, conflicting dates, and competing identities."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1397_box661_closeout import (
    ANDREW, ANTHONY, BARBARA, CARDS, CHESTER, HARRY, JOSEPH, OTTO, OUT, ROSHOLT,
)


class Box661Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {tuple(map(int,a.key.rsplit("-",2)[-2:])):a.person_id for a in cls.bundle.research_attempts}

    def at(self, field, where):
        return [v for v in getattr(self.bundle,field) if v.person_id==self.ids[where]]

    def test_cohort_has_all_rows_and_two_pages_without_colliding_attempt_keys(self):
        self.assertEqual(set(self.ids),{(400,r) for r in range(30,47)}|{(401,r) for r in range(1,16)})
        self.assertEqual(len(set(self.ids.values())),32)

    def test_rosholt_jobs_and_conflicting_dates_remain_separate(self):
        mill,eagle,spokane,olaf,commission,press,news,liaison = self.at("affiliations",ROSHOLT)
        self.assertIsNone(mill.employer_name_status)
        self.assertEqual((eagle.city,eagle.employer_name_status),("Eagle River","unnamed"))
        self.assertTrue(all(v.relationship_type=="student" for v in (spokane,olaf)))
        self.assertEqual(commission.start_date,"1942")
        self.assertIsNone(press.end_date)
        self.assertEqual(news.organization_name_as_found,"China News Service")
        self.assertTrue(news.last_civilian_pre_service)
        self.assertIsNone(liaison.start_date)
        self.assertIn("March 1943",liaison.date_precision)
        c, = [c for c in self.at("claims",ROSHOLT) if c.publication_status=="conflicting"]
        self.assertIn("summer 1940",c.claim_text)
        self.assertEqual([s.support_type for s in c.sources],["supports","contradicts","contradicts"])

    def test_rochester_title_does_not_confirm_the_other_filing_or_oss_transition(self):
        hamburg,harvard,omaha,army,rochester = self.at("affiliations",HARRY)
        self.assertEqual(hamburg.relationship_type,"student")
        self.assertTrue(all(v.claim_confidence=="medium" for v in (harvard,omaha,army)))
        self.assertEqual(rochester.role_title,"English instructor")
        self.assertTrue(rochester.last_civilian_pre_service and not rochester.immediate_pre_oss)
        film, = self.at("affiliations",BARBARA)
        self.assertEqual(film.publication_status,"publish_qualified")
        self.assertEqual(film.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertIsNone(film.end_date)

    def test_intake_codes_and_alternate_name_cards_do_not_supply_employers(self):
        for where in CARDS:
            roles = self.at("affiliations",where)
            self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in roles))
            self.assertTrue(all(a.organization_key is None and a.employer_name_status is None for a in roles[1:]))
        self.assertEqual(self.at("affiliations",ANDREW)[0].role_title,"Enlisted Reserve Corps entry")
        self.assertEqual(self.at("affiliations",OTTO)[1].role_title,"Post office clerk category")
        for where,expected in ((JOSEPH,"withheld_low_confidence"),(CHESTER,"conflicting"),(ANTHONY,"conflicting")):
            self.assertFalse(self.at("affiliations",where))
            c, = self.at("claims",where)
            self.assertEqual(c.publication_status,expected)
