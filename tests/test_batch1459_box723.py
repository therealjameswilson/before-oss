import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1459_box723_closeout import OUT, P, ROWS, roles


class Box723ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_all_filings_remain_distinct_including_the_out_of_sequence_row(self):
        attempts = self.bundle.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}),31)
        self.assertEqual({a.key for a in attempts},{f"{P}p{g}-attempt-{r}" for g,r in ROWS})
        self.assertIn(f"{P}p435-attempt-6",{a.key for a in attempts})
        self.assertTrue(all(a.completed_at for a in attempts))

    def test_reserve_entry_and_student_category_are_distinct(self):
        entry,student = roles(434,21)
        self.assertEqual((entry["kind"],entry["start"]),("military_assignment","1942-12-11"))
        self.assertEqual(student["kind"],"student")
        self.assertIn("code304",student["support"])
        self.assertIsNone(student["org"])
        self.assertTrue(all(not a["immediate"] and not a["last"] for a in (entry,student)))

    def test_jesse_surname_conflict_withholds_the_civilian_category(self):
        claims={c.key:c for c in self.bundle.claims}
        self.assertEqual(claims["identity-jesse-l-smith-b889"].publication_status,"conflicting")
        self.assertEqual(claims["occupation-jesse-l-smith-b889"].publication_status,"withheld_low_confidence")
        self.assertEqual(roles(434,24),[])

    def test_occupation_and_candidate_evidence_do_not_name_an_employer(self):
        oil,=(a for a in self.bundle.affiliations if a.key=="jack-c-smith-occupation-b888")
        self.assertIn("petroleum and coal",oil.occupation)
        self.assertIsNone(oil.organization_key)
        self.assertFalse(oil.immediate_pre_oss or oil.last_civilian_pre_service)
        self.assertFalse(roles(434,29) or roles(435,6))
