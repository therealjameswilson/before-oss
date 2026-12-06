"""Confirm Box 697 separates occupations, schooling, and military intake."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1433_box697_closeout import CODES, OUT, ROWS, roles


class Batch1433Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_twenty_nine_filings_and_postwar_cutoff(self):
        self.assertEqual(set(ROWS),set(range(11,40)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),29)
        self.assertEqual(roles(24),[])
        self.assertNotIn(24,CODES)
        self.assertEqual([d["kind"] for d in roles(26)],["military_assignment","unknown"])
        self.assertIsNone(roles(26)[1]["org"])

    def test_schooling_work_and_french_service_are_not_conflated(self):
        roles16=roles(16)
        self.assertEqual([r["kind"] for r in roles16],["employment","student","student","student"])
        self.assertEqual(roles16[0]["field"],"named")
        self.assertTrue(all(not r["immediate"] and not r["last"] for r in roles16+roles(12)))
        self.assertEqual([r["start"] for r in roles(12)],["1915","1916","1917","1943-01"])

    def test_writer_and_publisher_distinct(self):
        claim,=[c for c in self.bundle.claims if c.key=="felizia-seyd-author-b861"]
        self.assertIsNone(claim.affiliation_key)
        self.assertEqual(claim.claim_type,"occupation")
        self.assertTrue(any(c.source_key.endswith("passenger") for c in claim.sources))

    def test_columbia_consolidation_preserves_both_witnesses(self):
        a,b=[x for x in self.bundle.affiliations if x.person_id=="a3f4d0d6-d47f-5c05-9534-a161d6edae5e"]
        self.assertEqual((a.publication_status,b.publication_status),("published","rejected"))
        self.assertEqual((a.start_date,a.end_date,a.relationship_type),("1937","1938","student"))
        claim,=[c for c in self.bundle.claims if c.key=="peter-selz-columbia-other-b859"]
        self.assertEqual({s.source_key.rsplit("-",1)[-1] for s in claim.sources if s.support_type=="supports"},{"smithsonian","moma"})
