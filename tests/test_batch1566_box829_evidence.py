"""Box 829 safeguards exercised without the private Army source."""
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1566_box829_closeout import OUT, P, ROWS


class Box829EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affiliations = {a.key: a for a in cls.bundle.affiliations}
        cls.claims = {c.key: c for c in cls.bundle.claims}
        cls.attempts = {int(a.key.rsplit("-", 1)[1]): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}

    def test_siegfried_and_all_page_499_rows_have_a_second_attempt(self):
        self.assertEqual(set(self.attempts), {r for _, r in ROWS})
        self.assertEqual(len(self.people), 36)
        self.assertTrue(all(a.attempt_number == 2 for a in self.attempts.values()))
        self.assertIn("p. 495", self.attempts[42].query_text)

    def test_weyl_government_staff_employment_is_not_an_oss_assignment(self):
        for suffix in ("aaa", "fed", "bew"):
            a = self.affiliations[f"weyl-{suffix}-b1009"]
            self.assertEqual(a.relationship_type, "employment")
            self.assertEqual(a.employer_name_status, "named")
            self.assertFalse(a.immediate_pre_oss)
            self.assertEqual(a.last_civilian_pre_service, suffix == "bew")
        self.assertEqual(self.affiliations[P + "12-2"].relationship_type, "student")

    def test_wheat_keeps_two_card_observations_and_distinct_jack_filings(self):
        self.assertNotEqual(self.attempts[22].person_id, self.attempts[23].person_id)
        self.assertEqual(self.people[self.attempts[22].person_id].identity_status, "ambiguous")
        self.assertEqual(self.people[self.attempts[24].person_id].identity_status, "confirmed")
        self.assertEqual(self.people[self.attempts[24].person_id].research_status, "occupation_only_found")
        a, b = (self.affiliations[P + f"24-{i}"] for i in (1,2))
        self.assertEqual((a.role_title,b.role_title), ("Bakery-products production category","Actor or actress category"))
        for aff in (a,b):
            self.assertIsNone(aff.end_date)
            self.assertIsNone(aff.organization_key)
            self.assertFalse(aff.last_civilian_pre_service)

    def test_earlier_officer_post_and_student_roles_stay_distinct(self):
        swedish = self.affiliations["wetterhall-krigsskolan-b1009"]
        self.assertEqual(swedish.relationship_type, "military_assignment")
        self.assertEqual(swedish.claim_confidence, "high")
        self.assertTrue(any(s.source_key == P+"swedish-register"
                            for s in self.claims["military-wetterhall-krigsskolan-b1009"].sources))
        self.assertNotEqual(self.attempts[29].person_id,self.attempts[30].person_id)
        yale = self.affiliations["donald-wheeler-yale-b1009"]
        self.assertIsNone(yale.end_date)
        self.assertEqual(yale.publication_status, "publish_qualified")
        self.assertEqual(self.affiliations[P+"29-2"].relationship_type, "student")


if __name__ == "__main__":
    unittest.main()
