import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1121_page211_hogfoss import OUTPUT, PERSON, build


class HogfossReviewChecks(unittest.TestCase):
    def test_replay_date_boundaries_and_no_identified_school(self):
        data = build()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(OUTPUT.read_text()), data)
        attempt, = data["research_attempts"]
        self.assertEqual(attempt["person_id"], PERSON)
        by_relationship = {row["relationship_type"]: row for row in data["affiliations"]}
        self.assertEqual(set(by_relationship), {"unknown", "military_assignment"})
        self.assertNotIn("organization_key", by_relationship["unknown"])
        self.assertEqual(by_relationship["unknown"]["start_date"], "1941-04-23")
        self.assertEqual(by_relationship["military_assignment"]["end_date"], "1941-10-08")
        self.assertFalse(by_relationship["military_assignment"].get("immediate_pre_oss"))
        self.assertFalse(by_relationship["military_assignment"].get("last_civilian_pre_service"))
        self.assertEqual(data["person_updates"][0]["research_status"], "occupation_only_found")
