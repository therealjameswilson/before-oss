import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1103_page193_army as batch


class Page193ArmyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.payload)

    def test_fifteen_people_and_sixteen_reviewed_records_replay(self):
        self.assertEqual(json.loads(batch.OUTPUT.read_text(encoding="utf-8")), self.payload)
        attempts = self.bundle.research_attempts
        self.assertEqual({int(a.key.rsplit("-", 1)[1]) for a in attempts},
                         {1, 2, 4, 6, 9, 12, 16, 17, 21, 22, 31, 36, 41, 43, 45})
        self.assertEqual(len({a.person_id for a in attempts}), 15)
        self.assertTrue(all(a.attempt_number == 1 for a in attempts))
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(self.decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)])
        self.assertEqual(len({cid for cid, _, _ in self.decisions}), 16)
        self.assertEqual(sum(verdict == "accepted" for _, verdict, _ in self.decisions), 14)

    def test_workplace_spelling_and_chronology_follow_documentary_evidence(self):
        [aff] = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertEqual(aff.person_id, batch.CARL)
        self.assertEqual(aff.organization_name_as_found, "Von Duprin Division of Vannegut Hardware Company")
        org = next(o for o in self.bundle.organizations if o.key == aff.organization_key)
        self.assertEqual(org.canonical_name, "Vonnegut Hardware Company (Von Duprin Division)")
        self.assertEqual((aff.start_date, aff.end_date), ("1936-07", "1943"))
        self.assertTrue(aff.last_civilian_pre_service)
        self.assertFalse(aff.immediate_pre_oss)

    def test_hardinger_attendance_does_not_identify_teaching_employer(self):
        roles = [a for a in self.bundle.affiliations if a.person_id == batch.PHILIP]
        schools = {a.organization_name_as_found for a in roles if a.relationship_type == "student"}
        self.assertEqual(schools, {"University of Iowa", "University of Pittsburgh"})
        [occupation] = [a for a in roles if a.relationship_type == "unknown"]
        self.assertIsNone(occupation.organization_key)
        self.assertEqual(occupation.publication_status, "publish_qualified")

    def test_disputed_or_undefined_match_produces_no_role_and_repeat_yields_one_observation(self):
        no_role = {batch.HARBURG, batch.HARE, "9c27a266-4b9b-5953-a57e-ece22b58eae0"}
        self.assertFalse(no_role.intersection(a.person_id for a in self.bundle.affiliations))
        haritakis = [a for a in self.bundle.affiliations if a.key.endswith("-code-45")]
        self.assertEqual(len(haritakis), 1)
        self.assertEqual(haritakis[0].occupation, "general farmer")
        self.assertIsNone(haritakis[0].organization_key)
