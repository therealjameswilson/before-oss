"""Test name, archive-note and chronology boundaries in Box 692."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1428_box692_closeout import OUT, ROWS, roles


class Batch1428Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_complete_and_independent_filings(self):
        self.assertEqual(set(ROWS), set(range(12,46)))
        ids=[a.person_id for a in self.bundle.research_attempts]
        self.assertEqual(len(set(ids)),34)
        self.assertTrue(all(not roles(row) for row in (17,18,26,27,28,29,41,42)))
        self.assertEqual(ROWS[26][0],"Dharles R Scott")
        self.assertEqual(ROWS[33][2],"")
        self.assertEqual(ROWS[34][2],"British Ci")

    def test_scoleri_roster_is_context_and_unassigned_civilian_code(self):
        item,=roles(15)
        self.assertEqual(item["start"],"1943-03-02")
        self.assertEqual(item["basis"],"temporal_relation_uncertain")
        self.assertEqual(item["context"],("paglia","wartime-roster"))
        claim,=(c for c in self.bundle.claims if c.key.endswith("-15-1-claim"))
        self.assertEqual([s.support_type for s in claim.sources if s.source_key.endswith("paglia")],["context_only"])

    def test_coded_student_reserve_and_oil_boundaries(self):
        for row in (14,25):
            intake,study=roles(row)
            self.assertEqual(study["kind"],"student")
            self.assertIsNone(study["org"])
            self.assertFalse(intake["immediate"])
        reserve, work=roles(20)
        self.assertIn("not the active-duty",reserve["timing"])
        self.assertIn("Railroad clerks",work["role"])
        _,attendance=roles(32)
        self.assertEqual(attendance["role"],"Attendants, filling stations and parking lots")
        self.assertIsNone(attendance["org"])
        self.assertTrue(all(not a.last_civilian_pre_service and not a.immediate_pre_oss for a in self.bundle.affiliations))
        self.assertEqual((len(self.bundle.affiliations),len(self.bundle.claims)),(11,11))
