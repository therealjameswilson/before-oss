import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1122_page212_closing import HOLLADAY, HOLBERG, OUTPUT, build


class Page212ClosingChecks(unittest.TestCase):
    def test_26_outcomes_are_replayable_and_not_claimed_as_exhaustive(self):
        data = build()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(OUTPUT.read_text()), data)
        self.assertEqual(len({p["person_id"] for p in data["person_updates"]}), 26)
        self.assertEqual(len({r["person_id"] for r in data["research_attempts"]}), 26)
        self.assertEqual({r["outcome"] for r in data["research_attempts"]}, {"source_reviewed"})
        self.assertTrue(all(p["manual_review_required"] for p in data["person_updates"]))

    def test_presbyterian_mission_is_not_a_named_employer(self):
        data = build()
        role, = data["affiliations"]
        self.assertEqual(role["person_id"], HOLLADAY)
        self.assertEqual(role["relationship_type"], "professional_affiliation")
        self.assertNotIn("employer_name_status", role)
        self.assertFalse(role.get("immediate_pre_oss"))
        self.assertFalse(role.get("last_civilian_pre_service"))

    def test_holberg_oss_evidence_is_not_earlier_service(self):
        identity, = [value for value in build()["claims"] if value["person_id"] == HOLBERG]
        self.assertEqual(identity["claim_type"], "identity")
        self.assertNotIn("affiliation_key", identity)
