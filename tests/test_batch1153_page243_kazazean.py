import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1153_page243_kazazean import OUT, build


class Page243KazazeanTests(unittest.TestCase):
    def setUp(self):
        raw = json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(raw,build())
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_civilian_and_army_stages_are_not_conflated(self):
        job, army = self.bundle.affiliations
        self.assertEqual(("War Department","employment",True,False),(
            job.organization_name_as_found,job.relationship_type,job.last_civilian_pre_service,job.immediate_pre_oss))
        self.assertEqual(("Army","military_assignment","probable_immediate",False),(
            army.organization_name_as_found,army.relationship_type,army.pre_oss_temporal_basis,army.immediate_pre_oss))
        self.assertTrue(all(any(r.support_type == "supports" and r.source_key.endswith("board") for r in c.sources)
                            for c in self.bundle.claims))

    def test_discrepant_index_field_is_not_corrected_or_confirmed(self):
        update, = self.bundle.person_updates
        self.assertEqual("high_confidence",update.identity_status)
        self.assertTrue(update.manual_review_required)
        self.assertIn("does not match and is not corrected",update.identity_evidence)
