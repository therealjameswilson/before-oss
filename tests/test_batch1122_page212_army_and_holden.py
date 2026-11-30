import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1122_page212_army_and_holden import HOLDEN, OUTPUT, build


class Page212ArmyChecks(unittest.TestCase):
    def test_reviewed_matches_are_separate_from_holds_and_postwar_work(self):
        data, decisions = build()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(OUTPUT.read_text()), data)
        self.assertEqual(len(data["research_attempts"]), 13)
        self.assertEqual(sum(d[1] == "accepted" for d in decisions), 9)
        self.assertEqual(sum(d[1] == "conflicting" for d in decisions), 3)
        observations = [a for a in data["affiliations"] if a["person_id"] != HOLDEN]
        self.assertEqual(len(observations), 8)
        student, = [a for a in observations if a["relationship_type"] == "student"]
        self.assertEqual(student["start_date"], "1943-06-25")
        self.assertTrue(all(a["start_date"] < "1945-10" for a in observations))
        self.assertTrue(all("organization_key" not in a for a in observations))
        self.assertTrue(all(a["pre_oss_temporal_basis"] == "temporal_relation_uncertain" for a in observations))

    def test_holden_agencies_separate_and_no_claim_of_immediate_transfer(self):
        data, _ = build()
        service = [a for a in data["affiliations"] if a["person_id"] == HOLDEN]
        self.assertEqual([a["organization_name_as_found"] for a in service], [
            "Office of Production Management", "Office of Price Administration",
        ])
        self.assertEqual([a["start_date"] for a in service], ["1941", "1942-02-19"])
        self.assertTrue(all(a["relationship_type"] == "government_assignment" for a in service))
        self.assertTrue(all(not a.get("immediate_pre_oss") and not a.get("last_civilian_pre_service") for a in service))
