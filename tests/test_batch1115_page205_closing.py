"""Validate distinct first outcomes and negative evidence for p. 205."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1115_page205_army as army
from scripts import generate_batch1115_page205_closing as closing
from scripts import generate_batch1115_page205_opening as opening


class Page205ClosureTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_checkpoint_completes_all_distinct_first_reviews(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        bundles = (self.bundle, EvidenceBundle.model_validate(army.build()[0]), EvidenceBundle.model_validate(opening.build()))
        attempts = [a for b in bundles for a in b.research_attempts]
        self.assertEqual(27, len(self.bundle.research_attempts))
        self.assertEqual(46, len(attempts))
        self.assertEqual(46, len({a.person_id for a in attempts}))
        self.assertEqual([army.EARL], [a.person_id for a in attempts if a.attempt_number != 1])

    def test_harvard_is_not_an_employer_and_reported_earlier_job_is_qualified(self):
        named, = [a for a in self.bundle.affiliations if a.employer_name_status == "named"]
        self.assertEqual((closing.HERMANNS, "employment", "medium", "publish_qualified"),
                         (named.person_id, named.relationship_type, named.claim_confidence, named.publication_status))
        lecture, = [a for a in self.bundle.affiliations if a.organization_name_as_found == "Harvard Summer School"]
        self.assertEqual(("professional_affiliation", "temporal_relation_uncertain"),
                         (lecture.relationship_type, lecture.pre_oss_temporal_basis))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in self.bundle.affiliations))

    def test_no_unlinked_namesake_gets_a_career_or_an_alias(self):
        self.assertEqual({closing.HERMANNS}, {a.person_id for a in self.bundle.affiliations})
        self.assertTrue(all(not p.name_variants for p in self.bundle.person_updates))
        self.assertEqual({"identity"}, {c.claim_type for c in self.bundle.claims if c.person_id != closing.HERMANNS})
        self.assertEqual({"needs_identity_review"}, {p.research_status for p in self.bundle.person_updates if p.person_id == closing.HESLIP})
