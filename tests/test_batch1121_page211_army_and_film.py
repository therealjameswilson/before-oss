import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1121_page211_army import OUTPUT as ARMY_OUTPUT, build as build_army
from scripts.generate_batch1121_page211_focused import OUTPUT as FOCUSED_OUTPUT, PETER, RALPH, VILO, build as build_focused
from scripts.generate_batch1121_page211_hogfoss import PERSON as HOGFOSS
from scripts.generate_batch1121_page211_hohenadel import OUTPUT as ELSA_OUTPUT, PERSON as ELSA, build as build_elsa


class Page211Checks(unittest.TestCase):
    def test_army_replay_preserves_collision_boundaries(self):
        data, decisions = build_army()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(ARMY_OUTPUT.read_text()), data)
        self.assertEqual(len(data["research_attempts"]), 17)
        self.assertEqual(len(decisions), 21)
        self.assertEqual([d[1] for d in decisions].count("accepted"), 9)
        self.assertEqual([d[1] for d in decisions].count("rejected"), 2)
        self.assertEqual(len(data["affiliations"]), 6)
        approved = {p["person_id"] for p in data["person_updates"] if p["identity_status"] == "high_confidence"}
        self.assertTrue({p["person_id"] for p in data["affiliations"]} <= approved)
        student, = [a for a in data["affiliations"] if a["relationship_type"] == "student"]
        self.assertEqual(student["start_date"], "1943-10-07")
        self.assertTrue(all(a["pre_oss_temporal_basis"] == "temporal_relation_uncertain" for a in data["affiliations"]))
        self.assertTrue(all("organization_key" not in a for a in data["affiliations"]))

    def test_film_credits_identity_and_navy_chronology_stay_separate(self):
        data = build_focused()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(FOCUSED_OUTPUT.read_text()), data)
        self.assertEqual({p["person_id"] for p in data["person_updates"]}, {RALPH, VILO, PETER})
        affiliation, navy = data["affiliations"]
        self.assertEqual((affiliation["person_id"], affiliation["relationship_type"]), (RALPH, "professional_affiliation"))
        self.assertEqual(affiliation["start_date"], "1940")
        self.assertEqual((navy["person_id"], navy["pre_oss_temporal_basis"]), (RALPH, "temporal_relation_uncertain"))
        self.assertFalse(navy.get("immediate_pre_oss"))
        vilo, = [p for p in data["person_updates"] if p["person_id"] == VILO]
        self.assertEqual(vilo["name_variants"], ["Vilo L. Hoffmann"])
        self.assertNotIn("display_name", vilo)
        self.assertEqual({a["person_id"] for a in data["affiliations"]}, {RALPH})
        self.assertNotIn(HOGFOSS, {p["person_id"] for p in data["person_updates"]})

    def test_paid_university_appointment_is_held_for_identity_review(self):
        data = build_elsa()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(ELSA_OUTPUT.read_text()), data)
        affiliation, = data["affiliations"]
        claim, = data["claims"]
        self.assertEqual((affiliation["person_id"], affiliation["relationship_type"]), (ELSA, "employment"))
        self.assertEqual(affiliation["start_date"], "1937-10")
        self.assertEqual(affiliation["identity_confidence"], "probable")
        self.assertEqual((affiliation["publication_status"], claim["publication_status"]), ("needs_review", "needs_review"))
