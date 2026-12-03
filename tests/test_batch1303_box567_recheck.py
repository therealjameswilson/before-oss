from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1303_box567_recheck import (
    CARDS, CASES, CHICAGO, EARLY, FRENCH_DESK, JUSTIN, MAISON, MICHAEL, OUT, RICHARD,
)


class Box567RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {(int(a.key.split("-")[1][1:]), int(a.key.rsplit("-",1)[-1])): a
                        for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}
        cls.claims = {c.affiliation_key:c for c in cls.bundle.claims}
        cls.sources = {s.key:s.stable_url for s in cls.bundle.sources}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def test_audit_covers_both_pages_and_does_not_merge_namesakes(self):
        self.assertEqual(CASES.keys() | CARDS.keys(), self.attempts.keys())
        self.assertEqual(20, len(self.people))
        self.assertEqual({3}, {a.attempt_number for a in self.attempts.values()})
        self.assertEqual(Counter(needs_identity_review=7, requires_archival_review=7,
                                 needs_temporal_review=3, occupation_only_found=2, documented_prewar_employer_found=1),
                         Counter(p.research_status for p in self.people.values()))
        self.assertNotEqual(self.attempts[RICHARD].person_id, self.attempts[(346,42)].person_id)
        self.assertFalse(self.roles((346,42)))
        self.assertFalse(self.roles((346,44)))
        self.assertEqual(Counter(high=4, medium=5), Counter(c.claim_confidence for c in self.bundle.claims))

    def test_named_employment_has_direct_citation_and_no_inferred_last_role(self):
        a, = self.roles(JUSTIN)
        self.assertEqual(("Columbia University", "French instructor", "employment", "high"),
                         (a.organization_name_as_found, a.role_title, a.relationship_type, a.claim_confidence))
        self.assertFalse(a.immediate_pre_oss)
        self.assertFalse(a.last_civilian_pre_service)
        supporting = {self.sources[s.source_key] for s in self.claims[a.key].sources if s.support_type=="supports"}
        self.assertEqual({CHICAGO, MAISON}, supporting)
        contextual = {self.sources[s.source_key] for s in self.claims[a.key].sources if s.support_type=="context_only"}
        self.assertIn(FRENCH_DESK, contextual)

    def test_spelling_variant_codes_and_service_category(self):
        self.assertEqual(["Micheal J Obrien"], self.people[self.attempts[MICHAEL].person_id].name_variants)
        for row in CARDS:
            roles = self.roles(row)
            civilian, = [a for a in roles if a.relationship_type=="unknown"]
            self.assertIsNone(civilian.organization_key)
            self.assertEqual("medium", civilian.claim_confidence)
            military = [a for a in roles if a.relationship_type=="military_assignment"]
            self.assertEqual(len(military), int(row in EARLY))
            self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in roles))
