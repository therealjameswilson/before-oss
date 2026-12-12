"""Regression checks against the reviewed evidence bundle, without private inputs."""
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1564_box827_closeout import OUT, P, ROWS


class Box827EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affiliations = {a.key: a for a in cls.bundle.affiliations}
        cls.claims = {c.key: c for c in cls.bundle.claims}
        cls.attempts = {int(a.key.rsplit("-", 1)[1]): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}

    def test_both_pages_accounted_for_without_merging_the_two_werner_filings(self):
        self.assertEqual(set(self.attempts), {r for _p, r in ROWS})
        self.assertEqual(len(self.attempts), 31)
        self.assertEqual(len(self.people), 31)
        self.assertTrue(all(a.attempt_number == 2 for a in self.attempts.values()))
        self.assertNotEqual(self.attempts[45].person_id, self.attempts[46].person_id)
        self.assertIn("p. 497", self.attempts[46].query_text)
        self.assertIn("p. 498", self.attempts[1].query_text)

    def test_werble_civilian_handoff_is_not_an_immediate_oss_transfer(self):
        latest, earlier = (self.affiliations[P + f"41-{i}"] for i in (1, 2))
        self.assertEqual(latest.organization_name_as_found, "F-D-C Reports")
        self.assertEqual(latest.relationship_type, "self_employment")
        self.assertTrue(latest.last_civilian_pre_service)
        self.assertFalse(latest.immediate_pre_oss)
        self.assertIsNone(latest.end_date)
        self.assertEqual(earlier.organization_name_as_found, "International News Service")
        self.assertEqual(earlier.relationship_type, "employment")
        self.assertFalse(earlier.last_civilian_pre_service)
        self.assertEqual({s.source_key for s in self.claims[P + "41-1-claim"].sources
                          if s.support_type == "supports"}, {P + "werble-fda", P + "janssen"})

    def test_affiliations_do_not_promote_education_or_army_entry_to_employment(self):
        for key, kind, date in (("9-1", "student", "1939"), ("24-1", "military_assignment", "1942-05-13")):
            a = self.affiliations[P + key]
            self.assertEqual(a.relationship_type, kind)
            self.assertEqual(a.end_date if kind == "student" else a.start_date, date)
            self.assertFalse(a.immediate_pre_oss)
            self.assertFalse(a.last_civilian_pre_service)

    def test_preserves_identity_limits_of_firestone_and_weschler_records(self):
        a = self.affiliations["doris-werntz-firestone-b1008"]
        self.assertEqual(a.identity_confidence, "probable")
        self.assertEqual(a.publication_status, "publish_qualified")
        self.assertIsNone(a.end_date)
        self.assertFalse(a.last_civilian_pre_service)
        w = self.people[self.attempts[11].person_id]
        self.assertEqual(w.identity_status, "conflicting")
        self.assertEqual(self.claims["identity-roland-weschler-conflict-b1008"].publication_status, "conflicting")


if __name__ == "__main__":
    unittest.main()
