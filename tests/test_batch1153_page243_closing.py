import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1153_page243_closing import CASES, OUT, P, PAIR, build


class Page243ClosingTests(unittest.TestCase):
    def setUp(self):
        raw = json.loads(OUT.read_text(encoding="utf-8"))
        self.bundle = EvidenceBundle.model_validate(raw)
        self.by_row = {int(a.key.rsplit("-",1)[-1]): a for a in self.bundle.research_attempts}
        self.assertEqual(raw,build({row:a.person_id for row,a in self.by_row.items()}))

    def test_remaining_printed_rows_receive_distinct_first_reviews(self):
        self.assertEqual(set(CASES),set(self.by_row))
        self.assertEqual(28,len({a.person_id for a in self.by_row.values() if a.attempt_number==1}))
        self.assertEqual({"needs_identity_review":21,"requires_archival_review":7},
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_possible_same_name_duplicates_remain_independent(self):
        pair = {self.by_row[row].person_id for row in (24,25)}
        self.assertEqual(2,len(pair))
        self.assertEqual(2,len([u for u in self.bundle.person_updates if u.possible_duplicate_group==PAIR]))
        self.assertFalse(pair & {c.person_id for c in self.bundle.claims})
        self.assertIn("Box 394",self.by_row[24].query_text)
        self.assertIn("Box 392",self.by_row[25].query_text)

    def test_qualified_claims_are_not_immediate_or_verified(self):
        affiliations = {a.key.removeprefix(P):a for a in self.bundle.affiliations}
        self.assertEqual({"kavourias-cook","kaylor-purchasing","kearns-mercury"},set(affiliations))
        self.assertTrue(all((a.identity_confidence,a.claim_confidence,a.publication_status)==
                            ("probable","medium","publish_qualified") for a in affiliations.values()))
        self.assertFalse(any(a.immediate_pre_oss for a in affiliations.values()))
        self.assertIsNone(affiliations["kavourias-cook"].organization_key)
        self.assertFalse(affiliations["kaylor-purchasing"].last_civilian_pre_service)
        self.assertTrue(affiliations["kearns-mercury"].last_civilian_pre_service)
        self.assertEqual("gas distribution utility",self.bundle.organizations[0].organization_type)
