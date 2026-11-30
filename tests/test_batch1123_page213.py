import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1123_page213_army import OUTPUT as ARMY, build as army_bundle
from scripts.generate_batch1123_page213_closing import OUTPUT as CLOSING, URBAN, build as closing_bundle


class Page213Checks(unittest.TestCase):
    def test_replay_preserves_45_new_reviews(self):
        army, decisions = army_bundle()
        closing = closing_bundle()
        for path, data in ((ARMY, army), (CLOSING, closing)):
            EvidenceBundle.model_validate(data)
            self.assertEqual(json.loads(path.read_text()), data)
        self.assertEqual(len({p["person_id"] for data in (army, closing) for p in data["person_updates"]}), 45)
        self.assertEqual(Counter(d[1] for d in decisions),
                         {"accepted": 7, "probable": 1, "conflicting": 2, "rejected": 1})

    def test_codes_are_neither_employers_nor_immediate_affiliations(self):
        army, _ = army_bundle()
        self.assertEqual(len(army["affiliations"]), 6)
        held = {p["person_id"] for p in army["person_updates"] if p["identity_status"] != "high_confidence"}
        for role in army["affiliations"]:
            self.assertNotIn(role["person_id"], held)
            self.assertNotIn("organization_key", role)
            self.assertEqual(role["relationship_type"], "unknown")
            self.assertEqual(role["pre_oss_temporal_basis"], "temporal_relation_uncertain")

    def test_unc_candidate_is_not_published(self):
        closing = closing_bundle()
        role, = closing["affiliations"]
        claim, = closing["claims"]
        self.assertEqual(role["person_id"], URBAN)
        self.assertEqual((role["publication_status"], claim["publication_status"]), ("needs_review", "needs_review"))
        self.assertFalse(role.get("immediate_pre_oss"))
