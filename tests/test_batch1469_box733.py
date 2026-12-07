import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1469_box733_closeout import DUPLICATES, OUT, P, ROWS, roles


class Box733ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}

    def test_36_filings_have_33_distinct_research_outcomes(self):
        attempts=self.bundle.research_attempts
        self.assertEqual(len(ROWS)+len(DUPLICATES),36)
        self.assertEqual(len({a.person_id for a in attempts}),33)
        self.assertEqual({a.key for a in attempts},{f"{P}attempt-{r}" for r in ROWS})
        pair=next(a for a in attempts if a.key==P+"attempt-25")
        self.assertIn("printed rows 25 and 26",pair.query_text)

    def test_degrees_and_fellowship_are_not_civilian_employers(self):
        berlin,cornell,wisconsin,_=roles(8)
        self.assertEqual((berlin["kind"],cornell["kind"],wisconsin["kind"]),
                         ("student","professional_affiliation","student"))
        self.assertEqual((berlin["end"],wisconsin["end"]),("1933","1939"))
        self.assertTrue(self.affs["henry-spiegel-duquesne-b902"].last_civilian_pre_service)

    def test_spinelli_service_and_collaboration_are_not_last_employers(self):
        legion,rescue=roles(20)
        self.assertEqual((legion["kind"],rescue["kind"]),("military_assignment","professional_affiliation"))
        self.assertFalse(legion["immediate"] or rescue["last"])
        army=self.affs["veniero-spinelli-us-army-b902"]
        self.assertIsNone(army.start_date)
        self.assertIn("1943",army.date_precision)
        self.assertIsNone(self.affs["veniero-spinelli-fiat-b902"].end_date)

    def test_spingarn_reserve_commission_does_not_date_departure(self):
        _,reserve=roles(21)
        self.assertFalse(reserve["immediate"] or reserve["last"])
        self.assertIsNone(reserve["start"])
        self.assertIsNone(self.affs["edward-spingarn-trinity-b902"].end_date)
        self.assertEqual(self.affs["edward-spingarn-signal-corps-b902"].pre_oss_temporal_basis,"strongly_date_bounded")

    def test_shared_and_padded_cards_do_not_create_affiliations(self):
        self.assertEqual(roles(11),[])
        self.assertEqual(roles(27),[])
        self.assertFalse(roles(29)[0]["immediate"])
        self.assertIsNone(self.affs["william-j-spiropoulos-occupation-b903"].end_date)
