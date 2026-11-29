"""Do not give the uninitialed Heckman filing the named municipal employer."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1111_page201_heckman as heckman


class Page201HeckmanTests(unittest.TestCase):
    def test_municipal_job_with_two_visible_citations_only_on_initialed_profile(self):
        bundle = EvidenceBundle.model_validate(heckman.build())
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(heckman.OUTPUT.read_text(encoding="utf-8")))
        affiliation, = bundle.affiliations
        self.assertEqual(heckman.PERSON, affiliation.person_id)
        self.assertEqual("named", affiliation.employer_name_status)
        self.assertEqual("documented_prewar", affiliation.pre_oss_temporal_basis)
        self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)
        self.assertIsNone(affiliation.start_date)
        self.assertIsNone(affiliation.end_date)
        self.assertNotIn(heckman.OTHER, {p.person_id for p in bundle.person_updates})
        claim, = bundle.claims
        selected = {ref.source_key for ref in claim.sources if ref.support_type == "supports"}
        self.assertEqual({heckman.P+"1937", heckman.P+"1941"}, selected)
        self.assertTrue(all(a.attempt_number == 2 for a in bundle.research_attempts))
