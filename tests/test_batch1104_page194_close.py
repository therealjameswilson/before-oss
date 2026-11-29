"""Keep attributed pre-OSS roles separate from archival comparisons."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1104_page194_closing as closing
from scripts import generate_batch1104_page194_focused as focused


class Batch1104ClosingTests(unittest.TestCase):
    def test_bundles_reproduce_reviewed_inputs(self):
        for module in (closing, focused):
            self.assertEqual(EvidenceBundle.model_validate(module.build()),
                             EvidenceBundle.model_validate_json(module.OUTPUT.read_text(encoding="utf-8")))

    def test_all_28_first_reviews_and_one_archival_escalation_are_distinct(self):
        bundles = [EvidenceBundle.model_validate(m.build()) for m in (closing, focused)]
        attempts = [a for bundle in bundles for a in bundle.research_attempts]
        self.assertEqual(len({a.person_id for a in attempts}), 29)
        self.assertEqual(sum(a.attempt_number == 1 for a in attempts), 28)
        self.assertEqual(sum(a.attempt_number == 14 for a in attempts), 1)
        self.assertTrue(all(a.sources_reviewed >= 1 for a in attempts))
        self.assertEqual(bundles[0].affiliations, [])
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" for c in bundles[0].claims))

    def test_military_service_employer_and_school_are_not_conflated(self):
        bundle = EvidenceBundle.model_validate(focused.build())
        self.assertTrue(all(a.person_id == focused.HARPER for a in bundle.affiliations))
        self.assertEqual([a.relationship_type for a in bundle.affiliations if a.immediate_pre_oss], ["military_assignment"])
        self.assertEqual([a.organization_name_as_found for a in bundle.affiliations if a.last_civilian_pre_service], ["Reader's Digest"])
        self.assertEqual([a.organization_name_as_found for a in bundle.affiliations if a.relationship_type == "student"], ["Yale"])
        self.assertEqual(next(p for p in bundle.person_updates if p.person_id == focused.HARPER).personnel_category,
                         "commissioned_marine_corps_officer")

    def test_certainty_about_oss_identity_does_not_create_a_former_job(self):
        bundle = EvidenceBundle.model_validate(focused.build())
        marine = next(p for p in bundle.person_updates if p.person_id == focused.HARNICKER)
        self.assertEqual((marine.identity_status, marine.research_status), ("high_confidence", "requires_archival_review"))
        self.assertFalse(marine.commissioned_officer)
        harmer = next(p for p in bundle.person_updates if p.person_id == focused.HARMER)
        self.assertEqual((harmer.identity_status, harmer.research_status), ("ambiguous", "needs_identity_review"))
        self.assertNotIn("Hedley", harmer.identity_evidence)
