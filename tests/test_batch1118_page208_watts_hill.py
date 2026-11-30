"""Retain Watts Hill's explicit transfer and distinct civilian roles."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1118_page208_watts_hill as hill


class WattsHillPage208Tests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(hill.build())

    def test_bundle_replay_has_one_review_and_preserves_documented_variant(self):
        self.assertEqual(EvidenceBundle.model_validate_json(hill.OUTPUT.read_text()), self.bundle)
        person, = self.bundle.person_updates
        self.assertEqual((hill.PERSON, ["George Watts Hill"]), (person.person_id, person.name_variants))
        self.assertEqual([hill.PERSON], [a.person_id for a in self.bundle.research_attempts])

    def test_only_coi_is_immediate_and_only_bank_is_employment(self):
        immediate, = (a for a in self.bundle.affiliations if a.immediate_pre_oss)
        self.assertEqual((hill.P+"coi", "explicit_immediate", "government_assignment"),
                         (immediate.organization_key, immediate.pre_oss_temporal_basis, immediate.relationship_type))
        self.assertIsNone(immediate.end_date)
        job, = (a for a in self.bundle.affiliations if a.relationship_type == "employment")
        self.assertEqual(hill.P+"bank", job.organization_key)
        insurer, = (a for a in self.bundle.affiliations if a.organization_key == hill.P+"insurer")
        self.assertEqual("professional_affiliation", insurer.relationship_type)
        self.assertFalse(any(a.last_civilian_pre_service for a in self.bundle.affiliations))
