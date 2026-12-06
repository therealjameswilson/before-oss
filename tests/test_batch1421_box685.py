"""Keep Box 685 recruitment dates and performance credits evidence-bounded."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1421_box685_closeout import CARDS, CODES, LITERAL, OUT, P, ROWS, roles


class Batch1421Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_cohort_and_common_name_cases(self):
        self.assertEqual(set(ROWS), set(range(28, 46)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 18)
        self.assertEqual((len(CARDS), len(CODES), LITERAL[41], LITERAL[45]), (6, 5, 17, 18))
        for row in (30, 32, 34, 35, 39, 40, 41, 42, 43, 44):
            self.assertFalse(roles(row))

    def test_intake_occupations_do_not_imply_positions_or_employers(self):
        for row in CARDS:
            card, *occupation = roles(row)
            self.assertFalse(card["immediate"])
            if row in (29, 33, 45):
                self.assertEqual(card["role"], "Enlisted Reserve Corps intake")
            for observation in occupation:
                self.assertEqual((observation["kind"], observation["org"], observation["grade"]),
                                 ("unknown", None, "medium"))
                self.assertFalse(observation["last"])

    def test_cast_and_film_dates_stay_distinct(self):
        old_vic, broadway, film = roles(31)
        for work in (old_vic, broadway, film):
            self.assertEqual(work["kind"], "professional_affiliation")
            self.assertFalse(work["immediate"] or work["last"])
        self.assertEqual(old_vic["org"], "oldvic")
        self.assertIsNone(broadway["org"])
        self.assertIsNone(broadway["end"])
        self.assertEqual(film["basis"], "temporal_relation_uncertain")
        self.assertIsNone(film["start"])
        self.assertEqual(film["support"], ("afi",))

    def test_candidate_school_and_recruitment_boundaries(self):
        school, = (a for a in self.bundle.affiliations if a.key=="robert-schmitz-infantry-school-b847")
        self.assertEqual((school.start_date, school.end_date), (None, "1943-06"))
        self.assertTrue(school.immediate_pre_oss)
        self.assertEqual(roles(28)[0]["start"], "1942-10")
        recruit, = (a for a in self.bundle.affiliations if a.key=="william-schneeflock-air-corps-b847")
        self.assertIsNone(recruit.start_date)
        self.assertIsNone(recruit.occupation)
        self.assertEqual((recruit.identity_confidence,recruit.publication_status),("probable","publish_qualified"))
        doc, = (s for s in self.bundle.sources if s.key==P+"oregon")
        self.assertEqual(doc.access_date.isoformat() if hasattr(doc.access_date,"isoformat") else doc.access_date,"2026-10-16")
