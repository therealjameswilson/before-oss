import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1148_page238_chronologies as chronology
from scripts import generate_batch1148_page238_closing as closing


class Page238ClosingTests(unittest.TestCase):
    def test_all_remaining_profiles_have_one_saved_review(self):
        reviewed = EvidenceBundle.model_validate(chronology.build())
        held = EvidenceBundle.model_validate(closing.build())
        reviews = reviewed.research_attempts + held.research_attempts
        self.assertEqual(len(reviews), 31)
        self.assertEqual(len({attempt.person_id for attempt in reviews}), 31)
        self.assertTrue(all(a.attempt_number == 1 and a.sources_reviewed >= 1 and a.next_action for a in reviews))
        self.assertEqual(len(held.claims), 0)
        self.assertTrue(all(p.research_status in {closing.I, closing.R} for p in held.person_updates))
        jurtz = next(a for a in held.research_attempts if a.key.endswith("-24"))
        self.assertIn("Box 424", jurtz.next_action)

    def test_only_verified_sawmill_and_forestry_posts_are_named_employment(self):
        rows = EvidenceBundle.model_validate(chronology.build()).affiliations
        paid = [row for row in rows if row.relationship_type == "employment"]
        self.assertEqual(len(paid), 2)
        self.assertTrue(all(row.person_id == chronology.JUNCKER and row.employer_name_status == "named" for row in paid))
        self.assertTrue(all(not row.immediate_pre_oss and not row.last_civilian_pre_service for row in rows))
        junker = [row for row in rows if row.person_id == chronology.JUNKER]
        self.assertEqual({row.relationship_type for row in junker}, {"student", "professional_affiliation"})
        self.assertEqual(len({row.organization_key for row in junker}), len(junker))

    def test_army_between_two_stints_and_athens_snapshot_are_context(self):
        bundle = EvidenceBundle.model_validate(chronology.build())
        for name in ("army-interlude", "athens-roster"):
            claim = next(c for c in bundle.claims if c.key == chronology.P + name)
            self.assertEqual(claim.claim_type, "identity")
            self.assertIsNone(claim.affiliation_key)
            self.assertTrue(any(s.support_type == "supports" for s in claim.sources))
        self.assertNotIn(chronology.KACHIROUBAS, {a.person_id for a in bundle.affiliations})


if __name__ == "__main__":
    unittest.main()
