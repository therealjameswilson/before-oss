import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1475_box739_closeout import JBASE, OUT, P, ROWS


class Box739ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affiliations = {a.key: a for a in cls.bundle.affiliations}
        cls.claims = {c.key: c for c in cls.bundle.claims}
        cls.attempts = {a.key: a for a in cls.bundle.research_attempts}

    def test_all_16_filings_and_distinct_unresolved_roger_starr_profiles(self):
        self.assertEqual(set(ROWS), {1, *range(32, 47)})
        self.assertEqual(len(set(a.person_id for a in self.attempts.values())), 16)
        for row in (45, 46):
            pid = self.attempts[P + f"attempt-{row}"].person_id
            self.assertNotIn(pid, {a.person_id for a in self.affiliations.values()})
            self.assertIn("1944 translation", self.attempts[P + f"attempt-{row}"].research_notes)
        self.assertIn("p. 445 row 1;", self.attempts[P + "attempt-1"].query_text)
        self.assertFalse(any(a.last_civilian_pre_service or a.immediate_pre_oss for a in self.affiliations.values()))

    def test_mission_board_is_supported_earlier_employment(self):
        mission = self.affiliations[P + "35-1"]
        self.assertEqual((mission.relationship_type, mission.employer_name_status), ("employment", "named"))
        self.assertEqual((mission.start_date, mission.end_date), ("1909", "1941"))
        self.assertEqual(mission.identity_confidence, "high_confidence")
        self.assertIn(P + "todd", {s.source_key for s in self.claims[P + "35-1-claim"].sources})

    def test_joshua_identity_bridge_upgrades_work_but_keeps_student_separate(self):
        for suffix, kind in (("41-1","employment"),("41-2","employment"),("41-3","student")):
            key = JBASE + suffix
            self.assertEqual(self.affiliations[key].relationship_type, kind)
            self.assertEqual(self.affiliations[key].claim_confidence, "high")
            self.assertEqual(self.affiliations[key].employer_name_status, "named" if kind == "employment" else None)
            self.assertIn(P + "jta", {s.source_key for s in self.claims[key + "-claim"].sources})

    def test_intake_and_civilian_categories_do_not_establish_employers(self):
        self.assertEqual(self.affiliations[P + "32-1"].relationship_type, "military_assignment")
        roy = self.affiliations["roy-c-starr-row1-occupation-b909"]
        self.assertEqual(roy.relationship_type, "unknown")
        self.assertIsNone(roy.end_date)
        self.assertIsNone(roy.organization_key)
        self.assertEqual(self.affiliations[P + "39-1"].claim_confidence, "medium")
