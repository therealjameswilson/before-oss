import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1160_page250_kingman import NUMBERED, OUT, UNNUMBERED


class KingmanTests(unittest.TestCase):
    def test_only_the_numbered_filing_gets_the_documented_earlier_roles(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        jobs = bundle.affiliations
        self.assertEqual({NUMBERED}, {job.person_id for job in jobs})
        self.assertEqual(
            {
                "Philbrook Art Center": "employment",
                "Rhode Island School of Design": "employment",
                "National Park Service": "professional_affiliation",
            },
            {job.organization_name_as_found: job.relationship_type for job in jobs},
        )
        self.assertTrue(all(not job.immediate_pre_oss and not job.last_civilian_pre_service for job in jobs))
        updates = {item.person_id: item for item in bundle.person_updates}
        self.assertEqual("needs_identity_review", updates[UNNUMBERED].research_status)
        self.assertEqual("documented_prewar_employer_found", updates[NUMBERED].research_status)
        self.assertTrue(all(item.manual_review_required for item in updates.values()))
        self.assertEqual({NUMBERED, UNNUMBERED}, {item.person_id for item in bundle.research_attempts})
        self.assertEqual([5, 5, 6], sorted(len(claim.sources) for claim in bundle.claims))
