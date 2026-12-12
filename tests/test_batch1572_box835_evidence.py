"""Retain Box 835's documented assignments, actual affiliations, and unknowns."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1572_box835_closeout import OUT, P, ROWS


class Box835EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={a.key:a for a in b.research_attempts}
        cls.updates={u.person_id:u for u in b.person_updates}
        cls.aff={a.key:a for a in b.affiliations}
        cls.claims={c.key:c for c in b.claims}

    def test_all_25_filings_receive_a_new_documented_attempt(self):
        self.assertEqual(set(self.attempts),{f"{P}p{p}-attempt-{r}" for p,r in ROWS})
        self.assertEqual(len(self.updates),25)
        self.assertEqual({a.attempt_number for a in self.attempts.values()},{2})

    def test_wickes_has_a_military_predecessor_and_a_study_host_but_no_employer(self):
        army=self.aff[P+"33-1"]
        school=self.aff[P+"33-2"]
        self.assertTrue(army.immediate_pre_oss)
        self.assertEqual(army.relationship_type,"military_assignment")
        self.assertEqual(army.pre_oss_temporal_basis,"explicit_immediate")
        self.assertEqual(school.relationship_type,"student")
        self.assertFalse(school.immediate_pre_oss)
        for a in (army,school):
            self.assertFalse(a.last_civilian_pre_service)
            self.assertIsNone(a.employer_name_status)

    def test_funded_research_and_enrollment_do_not_become_employment(self):
        rows=[self.aff[P+f"41-{r}"] for r in (1,2,3)]
        self.assertEqual([a.relationship_type for a in rows],["student","professional_affiliation","student"])
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in rows))
        self.assertEqual(self.claims[P+"howard-identity"].claim_confidence,"high")
        self.assertIn("June 1943",self.claims[P+"howard-identity"].claim_text)

    def test_unlinked_cards_and_directories_do_not_create_jobs(self):
        for p,r in ((502,39),(503,5)):
            pid=self.attempts[f"{P}p{p}-attempt-{r}"].person_id
            self.assertFalse(any(a.person_id==pid for a in self.aff.values()))
        observations=[a for a in self.aff.values() if "army-occupation" in a.key]
        self.assertEqual(len(observations),5)
        for a in observations:
            self.assertIsNone(a.end_date)
            self.assertIsNone(a.organization_key)
            self.assertEqual(a.pre_oss_temporal_basis,"temporal_relation_uncertain")


if __name__=="__main__":
    unittest.main()
