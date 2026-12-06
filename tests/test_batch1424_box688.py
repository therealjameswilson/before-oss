"""Guard source scope, named-employer attribution and same-name boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1424_box688_closeout import CARDS, OUT, ROWS, roles


class Batch1424Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_unique_review_attempt_per_filing(self):
        self.assertEqual(set(ROWS), set(range(7, 26)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 19)
        self.assertEqual(ROWS[13][1], "1ST ST")
        self.assertEqual(ROWS[14][1], "P -5")

    def test_schubel_job_is_documented_in_1941_not_a_predicted_last_role(self):
        job, intake = roles(15)
        self.assertEqual((job["as_found"], job["field"], job["grade"]), ("Liberty Insurance Company", "named", "high"))
        self.assertEqual((job["support"], job["context"]), (("cranford",), ("army", "counties", "smithsonian")))
        self.assertIn("May 22, 1941", job["precision"])
        self.assertFalse(job["last"] or job["immediate"])
        self.assertEqual((intake["start"], intake["basis"]), ("1944-06-21", "temporal_relation_uncertain"))
        liberty, = (o for o in self.bundle.organizations if o.key.endswith("-liberty"))
        self.assertIn("Not merged with Liberty Mutual", liberty.normalization_notes)

    def test_reserve_entries_do_not_claim_first_duty_or_a_named_office(self):
        for row in (17, 25):
            reserve, group = roles(row)
            self.assertEqual(CARDS[row][2], "enlisted_reserve_corps")
            self.assertIn("Reserve Corps entry", reserve["role"])
            self.assertFalse(reserve["immediate"])
            self.assertEqual((group["kind"], group["grade"], group["org"]), ("unknown", "medium", None))

    def test_excluded_roles_and_shared_field(self):
        self.assertEqual(ROWS[21][4:6], ("probable", "needs_identity_review"))
        self.assertFalse(roles(21) or roles(14) or roles(19))
        self.assertEqual(roles(7)[0]["kind"], "military_assignment")
        self.assertFalse(roles(7)[0]["last"] or roles(7)[0]["immediate"])
