import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1166_page256_opening import OUT


class Page256OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_konomi_byline_and_school_not_counted_as_employers(self):
        affiliations = self.bundle.affiliations
        by_name = {a.organization_name_as_found: a for a in affiliations}
        for paper in ("Kashu Mainichi", "Rafu Shimpo"):
            self.assertEqual("named", by_name[paper].employer_name_status)
        self.assertEqual("professional_affiliation", by_name["The Japanese American News"].relationship_type)
        self.assertEqual("student", by_name["University of Southern California"].relationship_type)

    def test_koren_state_and_coordinator_roles_do_not_conflate_transfer(self):
        affiliations = self.bundle.affiliations
        self.assertEqual((10, 2), (len(affiliations), len(self.bundle.research_attempts)))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in affiliations))
        state, = [a for a in affiliations if a.organization_name_as_found == "Department of State"]
        self.assertEqual(("medium","temporal_relation_uncertain"),
                         (state.claim_confidence,state.pre_oss_temporal_basis))
