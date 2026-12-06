"""Ensure protected Army evidence stays distinct from employers and schooling."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1432_box696_closeout import CODES, OUT, RANKS, ROWS, roles


class Batch1432Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_filing_positions_and_unmapped_codes_are_preserved(self):
        self.assertEqual(set(ROWS), {(419,n) for n in range(26,47)} | {(420,n) for n in range(1,11)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),31)
        self.assertEqual(RANKS[419,41],"CAMDR")
        for pos in ((419,34),(420,1),(420,6)):
            self.assertNotIn(pos,CODES)
            self.assertEqual(len(roles(pos)),1)
            self.assertEqual(roles(pos)[0]["kind"],"military_assignment")

    def test_palmer_house_retains_both_army_dates_without_retyping_hotel_as_immediate(self):
        a, = [a for a in self.bundle.affiliations if a.key=="mario-semolich-palmer-house-b859"]
        c, = [c for c in self.bundle.claims if c.key=="mario-semolich-palmer-house-last-civilian-b859"]
        self.assertEqual((a.relationship_type,a.last_civilian_pre_service,a.immediate_pre_oss),("employment",True,False))
        self.assertIn("May 21",c.temporal_assessment)
        self.assertIn("May 23",c.temporal_assessment)
        self.assertTrue(any(s.source_key.endswith("board-cook") and s.support_type=="supports" for s in c.sources))

    def test_early_auxiliary_and_later_wac_are_distinct_from_school_and_employers(self):
        mary=roles((419,26))
        sera=roles((419,45))
        self.assertEqual((mary[0]["org"],mary[1]["role"],sera[0]["org"]),("waac","Maids, general","wac"))
        self.assertEqual((sera[2]["kind"],sera[2]["end"],sera[2]["field"]),("student","1943",None))
        self.assertFalse(any(x["immediate"] or x["last"] for x in (*mary,*sera)))

    def test_probable_owi_identity_and_holland_tunnel_do_not_fill_last_employer(self):
        owi, = [a for a in self.bundle.affiliations if a.organization_name_as_found=="Office of War Information"]
        tunnel, = [a for a in self.bundle.affiliations if a.organization_name_as_found=="Holland Tunnel construction project"]
        self.assertEqual((owi.identity_confidence,owi.publication_status),("probable","publish_qualified"))
        self.assertEqual(tunnel.employer_name_status,"unnamed")
        self.assertIsNone(tunnel.organization_key)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in (owi,tunnel)))
