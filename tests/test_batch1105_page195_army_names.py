"""Check temporal boundaries and disambiguation in the page 195 review."""

import unittest

from oss_research.analytics import eligible_affiliation
from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1105_page195_army as army
from scripts import generate_batch1105_page195_disambiguation as names


class Batch1105ArmyAndNamesTests(unittest.TestCase):
    def test_reproducible_evidence_and_distinct_attempts(self):
        bundles = []
        for module, value in [(army, army.build()[0]), (names, names.build())]:
            bundle = EvidenceBundle.model_validate(value)
            self.assertEqual(bundle, EvidenceBundle.model_validate_json(module.OUTPUT.read_text(encoding="utf-8")))
            bundles.append(bundle)
        attempts = [a for bundle in bundles for a in bundle.research_attempts]
        self.assertEqual(len(attempts), 13)
        self.assertEqual(len({a.person_id for a in attempts}), 13)

    def test_only_march_1942_observation_enters_verified_affiliation_total(self):
        items = EvidenceBundle.model_validate(army.build()[0]).affiliations
        verified = []
        for item in items:
            profile = {"identity_status": "high_confidence", "research_status": "occupation_only_found"}
            if eligible_affiliation(profile, dict(item.model_dump(), temporal_basis=item.pre_oss_temporal_basis)):
                verified.append(item.person_id)
            self.assertIsNone(item.employer_name_status)
            self.assertFalse(item.immediate_pre_oss or item.last_civilian_pre_service)
        self.assertEqual(verified, [army.DOCUMENTED])

    def test_shared_field_and_late_army_observation_do_not_leak_as_affiliations(self):
        data, decisions = army.build()
        matches = [decision for _, decision, _ in decisions]
        self.assertEqual(matches.count("accepted"), 5)
        self.assertEqual(matches.count("probable"), 1)
        bundle = EvidenceBundle.model_validate(data)
        for person_id in (army.SHARED, army.LATE):
            self.assertFalse(any(a.person_id == person_id for a in bundle.affiliations))
            self.assertTrue(any(c.person_id == person_id and c.publication_status == "withheld_low_confidence" for c in bundle.claims))

    def test_namesake_assignments_remain_private(self):
        bundle = EvidenceBundle.model_validate(names.build())
        self.assertEqual(bundle.affiliations, [])
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" for c in bundle.claims))
        self.assertTrue(all(p.manual_review_required and p.research_status == "needs_identity_review" for p in bundle.person_updates))
