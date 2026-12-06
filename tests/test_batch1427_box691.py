"""Guard Box 691 identity, source and chronology boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1427_box691_closeout import OUT, REPEATED, ROWS, roles


class Batch1427Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_distinct_printed_filings_get_distinct_review_records(self):
        self.assertEqual(set(ROWS), {(416,r) for r in range(31,47)} | {(417,r) for r in range(1,12)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),27)
        officer, = roles((416,31))
        technician, occupation = roles((416,32))
        self.assertEqual((officer["org"], officer["kind"], officer["grade"]),("columbia","student","medium"))
        self.assertEqual(technician["start"],"1943-08-26")
        self.assertIsNone(occupation["org"])
        self.assertFalse(roles((416,36)))

    def test_duplicate_bulk_card_is_one_intake_and_earlier_role_stays_qualified(self):
        entry, group = roles(REPEATED)
        self.assertEqual(entry["start"],"1943-02-28")
        self.assertIn("not counted twice",entry["timing"])
        self.assertIsNone(group["org"])
        self.assertEqual(roles((416,43))[0]["basis"],"documented_prewar")
        self.assertEqual(roles((416,39))[0]["basis"],"temporal_relation_uncertain")
        self.assertIn("does not establish the beginning of active duty",roles((416,39))[0]["timing"])

    def test_new_career_evidence_does_not_assert_unverified_employers(self):
        carnegie,=roles((416,41))
        self.assertEqual((carnegie["kind"],carnegie["grade"]),("professional_affiliation","medium"))
        self.assertEqual(set(carnegie["support"]),{"sanford-book","sanford-review"})
        pulp,=roles((417,7))
        yale,=roles((417,10))
        self.assertEqual((pulp["org"],pulp["field"],yale["kind"],yale["end"]),(None,"unnamed","student","1928"))
        self.assertTrue(all(not x.immediate_pre_oss and not x.last_civilian_pre_service for x in self.bundle.affiliations))
        self.assertEqual((len(self.bundle.affiliations),len(self.bundle.claims)),(25,25))

    def test_unmapped_codes_do_not_gain_a_trade_and_spelling_remains_printed(self):
        for row in (5,6,9):
            self.assertEqual(len(roles((417,row))),1)
        scinto = ROWS[417,5]
        self.assertEqual((scinto[0],scinto[-1]),("Phillip Scinto",["Philip Scinto"]))
        john_entry,john_group=roles((416,34))
        self.assertIn("miscellaneous products",john_group["role"])
        self.assertNotIn("piano",john_group["role"])
