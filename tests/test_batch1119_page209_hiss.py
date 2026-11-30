"""Preserve dated Hiss occupations without inferring an employer."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1119_page209_hiss as hiss


class Page209OpeningTests(unittest.TestCase):
    def test_dated_documentary_work_is_not_employment(self):
        bundle = EvidenceBundle.model_validate(hiss.build())
        self.assertEqual(EvidenceBundle.model_validate_json(hiss.OUTPUT.read_text()),bundle)
        self.assertEqual({("Author","1941"),("Photographer","1939")},
                         {(a.role_title,a.start_date) for a in bundle.affiliations})
        self.assertTrue(all(a.relationship_type=="unknown" and not a.organization_key and
                            not a.last_civilian_pre_service and not a.immediate_pre_oss
                            for a in bundle.affiliations))
