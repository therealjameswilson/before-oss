"""Box 701 source preservation and publication boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1437_box701_closeout import OUT, ROWS, roles


class Batch1437Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_two_charles_source_rows_receive_one_entity_review(self):
        self.assertEqual(set(ROWS),{(422,i) for i in range(20,47)}|{(423,i) for i in range(1,8)})
        self.assertEqual(ROWS[422,33],ROWS[422,34])
        self.assertEqual(len(self.bundle.person_updates),33)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),33)
        self.assertEqual(sum("Charles W Shearer" in a.query_text for a in self.bundle.research_attempts),1)

    def test_occupation_codes_never_name_employers_or_publish_padded_lead(self):
        for pos,date,page in (((422,23),"1942-11-03",171),((422,27),"1942-02-26",174),((423,2),"1942-04-17",171)):
            entry,occupation = roles(pos)
            self.assertEqual(entry["start"],date)
            self.assertEqual(occupation["kind"],"unknown")
            self.assertIsNone(occupation["org"])
            self.assertIn(f"code{page}",occupation["support"])
            self.assertFalse(any(x["immediate"] or x["last"] for x in (entry,occupation)))
        self.assertFalse(roles((422,43)))

    def test_military_predecessor_student_and_editorial_roles_are_distinct(self):
        by_key = {a.key:a for a in self.bundle.affiliations}
        sheeline = by_key["paul-sheeline-usaaf-b866"]
        self.assertIsNone(sheeline.end_date)
        self.assertTrue(sheeline.immediate_pre_oss)
        self.assertEqual(sheeline.relationship_type,"military_assignment")
        self.assertEqual(by_key["willard-sheeler-harvard-b866"].relationship_type,"student")
        self.assertEqual({r["kind"] for r in roles((423,3))},{"student","professional_affiliation"})
        self.assertFalse(any(a.relationship_type=="employment" for a in self.bundle.affiliations))

    def test_speculative_matches_are_withheld_from_public_note(self):
        for pid,term in (("b30e376c-848b-5d18-9d2a-a2065457a5b7","MGM"),
                         ("2f09ffb4-a915-5a30-8092-14ec955aec10","MGM"),
                         ("a6c2dd16-4840-5cdc-bf2b-fe84c147fe5d","Robert Bruce")):
            u, = [u for u in self.bundle.person_updates if u.person_id==pid]
            a, = [a for a in self.bundle.research_attempts if a.person_id==pid]
            self.assertNotIn(term,u.identity_evidence)
            self.assertNotIn(term,u.next_action)
            self.assertIn(term,a.rejection_reasons)
            self.assertFalse(any(f.person_id==pid for f in self.bundle.affiliations))
