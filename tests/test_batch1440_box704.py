"""Protection against turning a broad occupation, campus or wartime record into an employer."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1440_box704_closeout import CARDS, LITERALS, OUT, ROWS, roles


class Batch1440Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_each_printed_filing_has_a_distinct_review(self):
        self.assertEqual(set(ROWS), set(range(4,32)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),28)
        self.assertEqual((len(CARDS),len(LITERALS)),(7,15))

    def test_petroleum_is_not_a_named_employer(self):
        intake, civilian = roles(22)
        self.assertEqual(intake["start"],"1942-05-01")
        self.assertIn("production of petroleum",civilian["role"])
        self.assertEqual(civilian["kind"],"unknown")
        self.assertIsNone(civilian["org"])
        self.assertFalse(civilian["last"] or civilian["immediate"])
        self.assertEqual(roles(7)[1]["kind"],"student")

    def test_becker_last_civilian_preserved_without_immediate_transfer(self):
        becker, = (a for a in self.bundle.affiliations if a.key=="irving-sherman-agbecker-b868")
        self.assertTrue(becker.last_civilian_pre_service)
        self.assertFalse(becker.immediate_pre_oss)
        self.assertIsNone(becker.end_date)
        self.assertIn("1935",becker.role_title)
        self.assertEqual(roles(9)[0]["field"],"unnamed")
        self.assertEqual(roles(9)[1]["kind"],"student")

    def test_probable_educator_and_post_oss_memo_are_qualified(self):
        rockford, wesleyan, committee = roles(17)
        self.assertEqual((rockford["grade"],wesleyan["basis"],committee["kind"]),
                         ("medium","temporal_relation_uncertain","professional_affiliation"))
        self.assertFalse(roles(30))
        claim, = (c for c in self.bundle.claims if c.key.endswith("identity-shestople"))
        self.assertEqual(claim.claim_type,"identity")
        self.assertIsNone(claim.affiliation_key)
