import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1464_box728_closeout import DISPUTED, OUT, P, ROWS, roles


class Box728ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}

    def test_distinct_attempt_and_filing_per_person(self):
        attempts=self.bundle.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}),27)
        self.assertEqual({a.key for a in attempts},{f"{P}attempt-{r}" for rows in ROWS.values() for r in rows})
        self.assertNotEqual(ROWS[437][43][0],ROWS[437][44][0])
        self.assertEqual(ROWS[438][22][2],"unresolved")

    def test_raf_change_is_not_a_transfer_date(self):
        appointment,=roles((437,45))
        self.assertEqual(appointment["start"],"1930-05-26")
        self.assertFalse(appointment["immediate"] or appointment["last"])
        earlier=self.affs["vincent-sofiano-royal-air-force-b895"]
        self.assertEqual(earlier.pre_oss_temporal_basis,"probable_immediate")
        self.assertIsNone(earlier.end_date)

    def test_du_pont_and_government_assignments_remain_separate(self):
        work=self.affs["alexis-sommaripa-dupont-b896"]
        board=self.affs["alexis-sommaripa-quartermaster-board-b896"]
        owi=self.affs["alexis-sommaripa-owi-b896"]
        self.assertEqual((work.relationship_type,board.relationship_type,owi.relationship_type),
                         ("employment","government_assignment","government_assignment"))
        self.assertTrue(work.last_civilian_pre_service)
        self.assertFalse(work.immediate_pre_oss or board.last_civilian_pre_service)
        self.assertEqual(owi.publication_status,"publish_qualified")
        self.assertIsNone(work.end_date)
        self.assertIsNone(owi.end_date)

    def test_no_attributions_from_disputed_fields_or_as_civilian_end_dates(self):
        self.assertTrue(all(not roles(r) for r in DISPUTED))
        self.assertIsNone(self.affs["tony-a-solferino-occupation-b896"].end_date)
        self.assertIsNone(self.affs["george-j-solomon-occupation-b896"].end_date)
        self.assertEqual(roles((438,12))[0]["start"],"1942-05-02")
