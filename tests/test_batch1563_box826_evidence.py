"""Regression checks for the reviewed evidence without requiring the private Army file."""
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1563_box826_closeout import OUT, P, ROWS


class Box826EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affiliations = {a.key: a for a in cls.bundle.affiliations}
        cls.claims = {c.key: c for c in cls.bundle.claims}
        cls.attempts = {int(a.key.rsplit("-", 1)[1]): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}

    def test_scopes_second_attempts_to_each_printed_filing(self):
        self.assertEqual(set(self.attempts), set(range(13, 41)))
        self.assertEqual(set(self.attempts), set(ROWS))
        self.assertEqual(len(self.people), 28)
        self.assertEqual({a.attempt_number for a in self.attempts.values()}, {2})
        left, right = (self.people[self.attempts[r].person_id] for r in (31, 32))
        self.assertNotEqual(left.person_id, right.person_id)
        self.assertEqual((left.identity_status, right.identity_status), ("ambiguous", "ambiguous"))

    def test_does_not_turn_school_attendance_into_an_employer_or_a_transfer(self):
        study = self.affiliations[P + "15-1"]
        self.assertEqual(study.organization_name_as_found, "Wellesley College")
        self.assertEqual(study.relationship_type, "student")
        self.assertFalse(study.immediate_pre_oss)
        self.assertFalse(study.last_civilian_pre_service)
        self.assertEqual(
            {s.source_key for s in self.claims[P + "15-1-claim"].sources},
            {P + "legenda", P + "pickin"},
        )

    def test_withdraws_prior_mechanic_claim_without_erasing_conflict(self):
        person = self.people[self.attempts[23].person_id]
        self.assertEqual(person.research_status, "conflicting_sources")
        self.assertEqual(self.affiliations["john-h-wennberg-army-occupation-row23-b1007"].publication_status,
                         "rejected")
        self.assertEqual(self.claims["occupation-john-h-wennberg-row23-b1007"].publication_status,
                         "rejected")
        self.assertEqual(self.claims[P + "wennberg-conflict"].publication_status, "conflicting")

    def test_preserves_date_and_relationship_limits_of_army_evidence(self):
        for r, date in ((39, "1940-09-16"), (40, "1942-02-02")):
            army = self.affiliations[P + f"{r}-1"]
            self.assertEqual(army.relationship_type, "military_assignment")
            self.assertEqual(army.start_date, date)
            self.assertFalse(army.immediate_pre_oss)
            self.assertFalse(army.last_civilian_pre_service)
        werbell = self.affiliations["werbell-army-b1007"]
        self.assertEqual(werbell.publication_status, "publish_qualified")
        self.assertIsNone(werbell.end_date)


if __name__ == "__main__":
    unittest.main()
