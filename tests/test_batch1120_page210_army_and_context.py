import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1120_page210_army import OUTPUT as ARMY_OUTPUT, build as build_army
from scripts.generate_batch1120_page210_context import (
    GERARD, JANE, MYRON_I, MYRON_II, OUTPUT as CONTEXT_OUTPUT, build as build_context,
)


class Page210Checks(unittest.TestCase):
    def test_army_replay_and_temporal_boundaries(self):
        data, decisions = build_army()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(ARMY_OUTPUT.read_text()), data)
        self.assertEqual(len(data["research_attempts"]), 9)
        self.assertEqual(len(decisions), 9)
        self.assertEqual([item[1] for item in decisions].count("accepted"), 7)
        named, = [a for a in data["affiliations"] if a.get("organization_key")]
        self.assertEqual(named["organization_name_as_found"], "United States Television Manufacturing Corporation")
        self.assertEqual(named["claim_confidence"], "confirmed")
        self.assertEqual(named["pre_oss_temporal_basis"], "documented_prewar")
        self.assertFalse(named.get("immediate_pre_oss", False))
        self.assertFalse(named.get("last_civilian_pre_service", False))
        self.assertEqual(len([a for a in data["affiliations"] if a["person_id"] == named["person_id"]]), 2)
        student, = [a for a in data["affiliations"] if a["relationship_type"] == "student"]
        self.assertEqual(student["start_date"], "1943-06-09")
        holds = {p["person_id"] for p in data["person_updates"]
                 if p["research_status"] in {"conflicting_sources", "needs_identity_review", "requires_archival_review"}}
        self.assertFalse(holds & {a["person_id"] for a in data["affiliations"]})

    def test_attendance_and_unresolved_people_remain_separate(self):
        data = build_context()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(CONTEXT_OUTPUT.read_text()), data)
        self.assertEqual({a["person_id"] for a in data["research_attempts"]}, {GERARD, JANE, MYRON_I, MYRON_II})
        student, = data["affiliations"]
        self.assertEqual((student["person_id"], student["relationship_type"]), (GERARD, "student"))
        self.assertEqual(student["organization_name_as_found"], "University of Detroit")
        for p in data["person_updates"]:
            if p["person_id"] in (MYRON_I, MYRON_II):
                self.assertEqual(p["identity_status"], "ambiguous")
                self.assertEqual(p["research_status"], "needs_identity_review")
