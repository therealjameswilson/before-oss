"""Historical limits on the two opening page 210 reviews."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1120_page210_hjelvik as hjelvik
from scripts import generate_batch1120_page210_hockmeyer as hockmeyer


class Page210OpeningTests(unittest.TestCase):
    def test_army_occupation_does_not_name_an_employer(self):
        b=EvidenceBundle.model_validate(hjelvik.build())
        self.assertEqual(b,EvidenceBundle.model_validate_json(hjelvik.OUTPUT.read_text()))
        a,=b.affiliations
        self.assertIsNone(a.organization_key)
        self.assertEqual(("unknown","temporal_relation_uncertain"),(a.relationship_type,a.pre_oss_temporal_basis))
        self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)

    def test_later_company_presidency_is_not_projected_backwards(self):
        b=EvidenceBundle.model_validate(hockmeyer.build())
        self.assertEqual(b,EvidenceBundle.model_validate_json(hockmeyer.OUTPUT.read_text()))
        a,=b.affiliations
        self.assertEqual("employment",a.relationship_type)
        self.assertIn("1936",a.date_precision)
        self.assertNotIn("president",a.role_title.lower())
        self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
