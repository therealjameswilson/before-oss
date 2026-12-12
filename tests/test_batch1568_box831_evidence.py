"""Box 831 guards for chronology, protected-field collision, and name-only leads."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1568_box831_closeout import OUT, P, ROWS


class Box831EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        batch = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.claims = {c.key:c for c in batch.claims}
        cls.affiliations = {a.key:a for a in batch.affiliations}
        cls.people = {p.person_id:p for p in batch.person_updates}
        cls.attempts = {int(a.key.rsplit("-",1)[1]):a for a in batch.research_attempts}

    def test_second_inspections_account_for_every_record(self):
        self.assertEqual(set(self.attempts), set(ROWS))
        self.assertEqual(len(self.people), 22)
        self.assertTrue(all(a.attempt_number==2 and a.next_action for a in self.attempts.values()))

    def test_chicago_employment_retained_without_invented_separation(self):
        a=self.affiliations["john-whitaker-chicago-daily-news-b1010"]
        self.assertEqual(a.relationship_type,"employment")
        self.assertEqual(a.claim_confidence,"high")
        self.assertIsNone(a.end_date)
        self.assertFalse(a.last_civilian_pre_service)
        self.assertFalse(a.immediate_pre_oss)
        c=self.claims["last-civilian-john-whitaker-chicago-daily-b1010"]
        self.assertEqual(c.claim_type,"other_pre_oss_affiliation")
        self.assertIn(P+"newberry",{l.source_key for l in c.sources})

    def test_reserve_and_army_dates_are_observations(self):
        for r in (17,22,32,33):
            a,=[a for a in self.affiliations.values() if a.person_id==self.attempts[r].person_id]
            self.assertIsNone(a.end_date)
            self.assertIsNone(a.organization_key)
            self.assertEqual(a.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertEqual(self.affiliations["nelson-b-whitaker-army-occupation-row22-b1010"].relationship_type,"student")

    def test_namesake_positions_and_shared_number_do_not_become_jobs(self):
        for r in (18,35,36):
            self.assertNotIn(self.attempts[r].person_id,{a.person_id for a in self.affiliations.values()})
        self.assertEqual(self.people[self.attempts[18].person_id].identity_status,"conflicting")
        self.assertIn("p. 502 row 17",self.claims["identity-charles-whitaker-conflict-b1010"].match_notes)
        self.assertEqual(self.affiliations["bennett-white-kentucky-affiliation-b1010"].relationship_type,"professional_affiliation")


if __name__=="__main__":
    unittest.main()
