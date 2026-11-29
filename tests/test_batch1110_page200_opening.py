"""Make the new Gulf evidence and the two Army law candidates auditable."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1110_page200_opening as opening


class Page200OpeningTests(unittest.TestCase):
    def test_bundle_keeps_employment_and_the_candidate_roster_distinct(self):
        bundle = EvidenceBundle.model_validate(opening.build())
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(opening.OUTPUT.read_text(encoding="utf-8")))
        gulf, = [a for a in bundle.affiliations if a.employer_name_status == "named"]
        self.assertEqual((gulf.person_id, gulf.organization_name_as_found, gulf.pre_oss_temporal_basis),
                         (opening.CHRISTIANSEN, "Gulf Oil", "documented_prewar"))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertTrue(all(a.publication_status == "publish_qualified" for a in bundle.affiliations if a.person_id == opening.HECHT))
        self.assertNotIn(opening.HAYS, {a.person_id for a in bundle.affiliations})
        self.assertEqual({a.person_id for a in bundle.research_attempts if a.attempt_number == 1}, {opening.HECHT, opening.HAYS})
