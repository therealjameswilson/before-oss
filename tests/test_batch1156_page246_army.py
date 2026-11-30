import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1156_page246_army import CASES, OUT


class Page246ArmyTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        self.attempts = {int(a.key.rsplit("-", 1)[-1]): a for a in self.bundle.research_attempts}

    def test_dated_army_observations_do_not_become_named_employers(self):
        self.assertEqual(set(CASES), set(self.attempts))
        self.assertEqual(16, len({a.person_id for a in self.attempts.values()}))
        self.assertEqual({"high": 2, "medium": 2}, Counter(a.claim_confidence for a in self.bundle.claims))
        self.assertEqual({"published": 2, "publish_qualified": 2},
                         Counter(a.publication_status for a in self.bundle.affiliations))
        self.assertTrue(all(a.organization_key is None and a.employer_name_status is None
                            and not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in self.bundle.affiliations))
        self.assertEqual({"Student"}, {a.role_title for a in self.bundle.affiliations if a.relationship_type == "student"})

    def test_elton_wartime_evidence_and_junior_are_not_transferred_to_other_rows(self):
        roles = {c.person_id for c in self.bundle.claims}
        self.assertNotIn(self.attempts[25].person_id, roles)
        self.assertIn("not a preceding assignment", self.attempts[25].research_notes)
        self.assertIn(self.attempts[7].person_id, roles)
        self.assertNotIn(self.attempts[6].person_id, roles)
        self.assertIn("Reserve", self.attempts[34].research_notes)
