import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1150_page240_army import CASES as ARMY
from scripts.generate_batch1150_page240_closing import CASES, KAPHERR, OUT, build


class Page240ClosingTests(unittest.TestCase):
    def setUp(self):
        self.raw = build()
        self.bundle = EvidenceBundle.model_validate(self.raw)

    def test_first_review_partition(self):
        from scripts.generate_batch1150_page240_opening import KAPP, KANT
        self.assertEqual(json.loads(OUT.read_text(encoding="utf-8")), self.raw)
        self.assertEqual(len({c[2] for c in CASES}), 26)
        groups = [set(c[0] for c in CASES), set(c[0] for c in ARMY), {25, 43}, {17, 41, 44}]
        self.assertEqual(46, sum(map(len, groups)))
        self.assertEqual(set(range(1, 47)), set.union(*groups))
        self.assertNotIn(KAPP, {c[2] for c in CASES})
        self.assertNotIn(KANT, {c[2] for c in CASES})
        self.assertTrue(all(a.attempt_number==1 and a.outcome=="source_reviewed" for a in self.bundle.research_attempts))

    def test_kapherr_education_and_early_activities_are_not_employment(self):
        self.assertEqual({KAPHERR}, {a.person_id for a in self.bundle.affiliations})
        self.assertEqual({"student","volunteer","unknown"}, {a.relationship_type for a in self.bundle.affiliations})
        self.assertEqual(2, sum(a.claim_confidence=="high" for a in self.bundle.affiliations))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))
        self.assertEqual(2, sum(a.organization_key is not None for a in self.bundle.affiliations))

    def test_sources_for_leads_do_not_become_employers(self):
        by_row = {c[0]:c for c in CASES}
        updates = {p.person_id:p for p in self.bundle.person_updates}
        for row in (20,22,30,31,34,42,45,46):
            self.assertEqual("needs_identity_review", updates[by_row[row][2]].research_status)
            self.assertFalse(any(a.person_id==by_row[row][2] for a in self.bundle.affiliations))
        self.assertNotEqual(by_row[30][2], by_row[31][2])
        self.assertIsNone(updates[by_row[30][2]].possible_duplicate_group)
        self.assertIsNone(updates[by_row[31][2]].possible_duplicate_group)
