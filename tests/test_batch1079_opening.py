import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1079_army_opening_bundle as army
from scripts import generate_batch1079_gillmor_bundle as gillmor
from scripts import generate_batch1079_gilks_bundle as gilks
from scripts import generate_batch1079_gilpatric_bundle as gilpatric


class Page169OpeningTest(unittest.TestCase):
    def test_gilpatric_records_the_agency_as_an_affiliation_not_employment(self):
        bundle = EvidenceBundle.model_validate(gilpatric.build_bundle())
        self.assertEqual(gilpatric.build_bundle(), json.loads(gilpatric.OUTPUT.read_bytes()))
        previous, = [a for a in bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual((previous.organization_key, previous.relationship_type), ("bew", "government_assignment"))
        self.assertEqual({a.relationship_type for a in bundle.affiliations},
                         {"government_assignment", "student", "professional_affiliation"})
        self.assertFalse(any(a.last_civilian_pre_service for a in bundle.affiliations))

    def test_gilks_project_credit_does_not_create_employer_or_transfer(self):
        bundle = EvidenceBundle.model_validate(gilks.build_bundle())
        self.assertEqual(gilks.build_bundle(), json.loads(gilks.OUTPUT.read_bytes()))
        self.assertEqual({a.relationship_type for a in bundle.affiliations},
                         {"military_assignment", "professional_affiliation"})
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service or a.employer_name_status
                             for a in bundle.affiliations))

    def test_gillmor_publisher_is_named_but_coi_is_only_a_letter_lead(self):
        bundle = EvidenceBundle.model_validate(gillmor.build_bundle())
        self.assertEqual(gillmor.build_bundle(), json.loads(gillmor.OUTPUT.read_bytes()))
        work, = bundle.affiliations
        self.assertEqual((work.organization_name_as_found, work.role_title), ("Friday Magazine", "publisher"))
        self.assertFalse(work.immediate_pre_oss or work.last_civilian_pre_service)
        wartime, = [claim for claim in bundle.claims if claim.claim_type == "identity"]
        self.assertIsNone(wartime.affiliation_key)

    def test_exact_army_leads_never_set_employer_or_immediate_predecessor(self):
        bundle = EvidenceBundle.model_validate(army.build_bundle())
        self.assertEqual(army.build_bundle(), json.loads(army.OUTPUT.read_bytes()))
        self.assertEqual({a.person_id for a in bundle.affiliations}, {row[1] for row in army.ROWS})
        self.assertEqual(len(bundle.affiliations), 8)
        self.assertTrue(all(a.relationship_type == "unknown" and not a.organization_key and
                            not a.immediate_pre_oss and not a.last_civilian_pre_service for a in bundle.affiliations))
