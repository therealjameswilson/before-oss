import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1102_page192_closing as batch


class Page192ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.payload)

    def test_reproducible_first_attempts_for_the_other_24_filings(self):
        self.assertEqual(json.loads(batch.OUTPUT.read_text(encoding="utf-8")), self.payload)
        attempts = self.bundle.research_attempts
        self.assertEqual({int(a.key.rsplit("-", 1)[1]) for a in attempts},
                         {3, 5, 8, 9, 11, 13, 15, 16, 17, 18, 20, 22, 23, 25, 27, 29, 32, 35, 39, 40, 41, 42, 43, 46})
        self.assertEqual(len({a.person_id for a in attempts}), 24)
        self.assertTrue(all(a.attempt_number == 1 and a.next_action for a in attempts))

    def test_fenchow_is_a_qualified_placement_not_paid_employment(self):
        [role] = self.bundle.affiliations
        [school] = self.bundle.organizations
        self.assertEqual(role.person_id, batch.BERNICE)
        self.assertEqual(school.canonical_name, "Ming I Middle School")
        self.assertEqual(role.organization_key, school.key)
        self.assertEqual((role.relationship_type, role.identity_confidence, role.publication_status),
                         ("professional_affiliation", "probable", "publish_qualified"))
        self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service or role.employer_name_status)
        [claim] = [c for c in self.bundle.claims if c.person_id == batch.BERNICE]
        self.assertEqual(claim.claim_confidence, "medium")
        self.assertIn("no independently documented date or role in OSS", claim.identity_match_assessment)
        self.assertIn(batch.P + "frus", {r.source_key for r in claim.sources})

    def test_pair_keeps_two_people_without_enrolling_or_employing_either(self):
        by_id = {p.person_id: p for p in self.bundle.person_updates}
        for pid in batch.CECELIAS:
            self.assertEqual(by_id[pid].possible_duplicate_group, batch.PAIR)
            self.assertEqual(by_id[pid].research_status, "needs_identity_review")
        self.assertEqual(len([c for c in self.bundle.claims if c.person_id in batch.CECELIAS]), 2)
        self.assertFalse(batch.CECELIAS.intersection(a.person_id for a in self.bundle.affiliations))
