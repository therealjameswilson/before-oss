import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1456_box720_closeout import OUT, P, roles


class Box720ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_both_smiley_filings_remain_and_teaching_moves_to_initialed_filing(self):
        attempts = {a.key: a.person_id for a in self.b.research_attempts}
        bare, initialed = attempts[P+"attempt-33"], attempts[P+"attempt-34"]
        self.assertNotEqual(bare, initialed)
        updates = {u.person_id: u for u in self.b.person_updates}
        self.assertTrue(updates[bare].replace_name_variants)
        self.assertEqual(updates[bare].name_variants, ["Smiley, Jane"])
        self.assertEqual(updates[bare].possible_duplicate_group, updates[initialed].possible_duplicate_group)
        self.assertEqual(updates[initialed].identity_status, "high_confidence")
        roles = {a.key: a for a in self.b.affiliations}
        self.assertEqual(roles["jane-smiley-alfred-school-b885"].publication_status, "rejected")
        teaching = roles[P+"34-2"]
        self.assertEqual(teaching.person_id, initialed)
        self.assertEqual(teaching.employer_name_status, "unnamed")
        self.assertFalse(teaching.immediate_pre_oss or teaching.last_civilian_pre_service)
        self.assertEqual(roles[P+"34-1"].relationship_type, "student")

    def test_army_reserve_and_civilian_groupings_do_not_supply_oss_dates(self):
        for r in (24, 35):
            self.assertIn("Reserve Corps", roles(r)[0]["role"])
            self.assertFalse(roles(r)[0]["immediate"])
        for a in self.b.affiliations:
            if a.key.endswith("-occupation-b885"):
                self.assertEqual(a.pre_oss_temporal_basis, "temporal_relation_uncertain")
                self.assertIsNone(a.organization_key)
                self.assertIsNone(a.start_date)

    def test_all_printed_filings_have_distinct_attempts(self):
        attempts = self.b.research_attempts
        self.assertEqual({a.key for a in attempts}, {P+f"attempt-{r}" for r in range(20,45)})
        self.assertEqual(len({a.person_id for a in attempts}), 25)
        self.assertTrue(all(a.outcome=="source_reviewed" and a.completed_at for a in attempts))

    def test_casualty_roll_confirms_smillie_not_oss_chronology(self):
        claim, = (c for c in self.b.claims if c.key=="identity-thomas-t-smillie-b885")
        self.assertEqual(claim.claim_confidence,"confirmed")
        self.assertIn(P+"casualty",{s.source_key for s in claim.sources})
        self.assertFalse(roles(36)[1]["immediate"])
