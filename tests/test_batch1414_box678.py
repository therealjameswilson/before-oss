"""Box 678: documented institutions must not become guessed employers."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1414_box678_closeout import EARL_GROUP, OUT, ROWS, roles


class Batch1414Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)
        cls.affiliations = {a["key"]: a for a in cls.bundle["affiliations"]}

    def test_exact_box_and_unmerged_peer_filings(self):
        self.assertEqual(set(ROWS), set(range(20,45)))
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}), 25)
        peers = [u for u in self.bundle["person_updates"] if u.get("possible_duplicate_group")==EARL_GROUP]
        self.assertEqual(len({u["person_id"] for u in peers}), 2)
        self.assertFalse([a for a in self.bundle["affiliations"] if a["person_id"] in {u["person_id"] for u in peers}])

    def test_saros_agency_and_law_boundaries(self):
        law = self.affiliations["nicholas-saros-law-practice-b838"]
        self.assertFalse(law["last_civilian_pre_service"])
        self.assertIsNone(law["organization_name_as_found"])
        self.assertEqual(law["relationship_type"], "unknown")
        _, convention, district = roles(22)
        self.assertEqual(convention["start"], "1937-08")
        self.assertEqual(district["role"], "District lieutenant governor")
        self.assertTrue(all(x["kind"]=="professional_affiliation" and not x["last"] for x in (convention,district)))

    def test_sartiano_ocs_and_work_dates(self):
        ocs = self.affiliations["joseph-sartiano-army-b839"]
        music = self.affiliations["joseph-sartiano-music-b839"]
        self.assertTrue(ocs["immediate_pre_oss"])
        self.assertIn("257-43", ocs["date_precision"])
        self.assertFalse(music["last_civilian_pre_service"])
        self.assertIsNone(music["end_date"])
        self.assertEqual(roles(24)[0]["grade"], "medium")

    def test_appointments_without_final_dates(self):
        ku = self.affiliations["byron-sarvis-ku-b839"]
        self.assertEqual(ku["claim_confidence"], "medium")
        self.assertIsNone(ku["end_date"])
        self.assertFalse(ku["last_civilian_pre_service"])
        self.assertEqual(self.affiliations["francis-saul-usma-b839"]["pre_oss_temporal_basis"],
                         "temporal_relation_uncertain")
        self.assertEqual(roles(30)[1]["kind"], "student")
        self.assertFalse(roles(29))
