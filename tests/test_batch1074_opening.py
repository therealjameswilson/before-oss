import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1074_opening_bundle import GEIS, GELB, GELLERT, OUTPUT, P, build_bundle


class Page164OpeningTest(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_three_saved_first_attempts_and_a_citation_for_each_claim(self):
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, {GEIS, GELB, GELLERT})
        self.assertEqual(len(self.bundle.research_attempts), 3)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        self.assertTrue(all(any(s.support_type == "supports" for s in c.sources) for c in self.bundle.claims))

    def test_contributor_and_military_training_not_counted_as_employment(self):
        self.assertEqual({a.relationship_type for a in self.bundle.affiliations if a.person_id == GEIS},
                         {"professional_affiliation", "self_employment"})
        self.assertEqual({a.relationship_type for a in self.bundle.affiliations if a.person_id == GELB},
                         {"student", "military_assignment"})
        jobs = [a for a in self.bundle.affiliations if a.employer_name_status == "named"]
        self.assertEqual({(a.person_id, a.organization_key) for a in jobs}, {(GELLERT, "pesti"), (GELLERT, "mti")})

    def test_timing_conflict_is_separate_from_verified_earlier_roles(self):
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))
        conflict, = [c for c in self.bundle.claims if c.claim_confidence == "conflicting"]
        self.assertEqual(conflict.publication_status, "conflicting")
        self.assertEqual(conflict.person_id, GELLERT)
        self.assertIsNone(conflict.affiliation_key)
        self.assertEqual({s.source_key for s in conflict.sources}, {P + "veritas", P + "baron"})
