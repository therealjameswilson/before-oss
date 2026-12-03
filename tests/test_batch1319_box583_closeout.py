"""Verify Box 583 batch accounting and source-specific distinctions."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1319_box583_closeout import OUT, P, PAONE, PAPAJ, PAPAZ, PAPAZ_AF, PANT, PREVIOUS


class Box583CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={int(a.key.rsplit("-",1)[1]):a for a in cls.bundle.research_attempts}
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.attempts[k].person_id]

    def test_full_box_with_no_repeated_review(self):
        previous={k-35600 for k in PREVIOUS if 35612<=k<=35644}
        self.assertEqual((8,25),(len(previous),len(self.attempts)))
        self.assertFalse(previous&self.attempts.keys())
        self.assertEqual(set(range(12,45)),previous|self.attempts.keys())

    def test_white_and_case_is_an_earlier_employer_only(self):
        white,=self.roles(PANT)
        self.assertEqual(("White & Case","employment","named","documented_prewar","high"),
                         (white.organization_name_as_found,white.relationship_type,white.employer_name_status,
                          white.pre_oss_temporal_basis,white.claim_confidence))
        self.assertFalse(white.immediate_pre_oss)
        self.assertFalse(white.last_civilian_pre_service)
        self.assertIsNone(white.start_date)
        self.assertIsNone(white.end_date)

    def test_papajani_branch_correction_does_not_turn_school_or_insurance_into_employer(self):
        study,service=self.roles(PAPAJ)
        self.assertEqual(("student","University of Washington","1934","1935"),
                         (study.relationship_type,study.organization_name_as_found,study.start_date,study.end_date))
        self.assertEqual(("military_assignment","U.S. Navy"),(service.relationship_type,service.organization_name_as_found))
        u=self.updates[self.attempts[PAPAJ].person_id]
        self.assertEqual(("commissioned_naval_officer",True),(u.personnel_category,u.commissioned_officer))

    def test_board_claim_supersedes_the_group_pathway_as_immediate(self):
        army,lead=self.roles(PAPAZ)
        self.assertEqual(("confirmed",True,"1942-11-24","1943-10-08"),
                         (army.claim_confidence,army.immediate_pre_oss,army.start_date,army.end_date))
        self.assertEqual((PAPAZ_AF,"withheld_low_confidence",False),(lead.key,lead.publication_status,lead.immediate_pre_oss))

    def test_occupation_and_reserve_cards_do_not_create_named_employers(self):
        _,trade=self.roles(PAONE)
        self.assertIn("Railroad switchmen",trade.role_title)
        self.assertIsNone(trade.organization_key)
        for k in (32,42):
            self.assertIn("Reserve Corps entry",self.roles(k)[0].role_title)
            self.assertFalse(self.roles(k)[0].immediate_pre_oss)

    def test_conflicting_filings_remain_separate(self):
        self.assertNotEqual(self.attempts[38].person_id,self.attempts[43].person_id)
        self.assertFalse(self.roles(38))
        self.assertFalse(self.roles(43))
        grades=Counter(c.claim_confidence for c in self.bundle.claims if c.key.startswith(P))
        self.assertEqual(Counter(confirmed=1,high=2,medium=19),grades)
