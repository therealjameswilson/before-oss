"""Keep earlier petroleum journalism and schooling in their proper categories."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page275OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(__file__).resolve().parents[1]/"research"/"evidence-page275-opening_batch-1185_2026-12-01.json"
        cls.bundle=EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8"))

    def test_levy_worked_for_publications_not_oil_companies(self):
        jobs=[a for a in self.bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual({a.organization_name_as_found for a in jobs},{"Fortune magazine","Petroleum Press Service"})
        sectors={o.key:o.sector for o in self.bundle.organizations}
        self.assertTrue(all(sectors[a.organization_key]=="journalism_and_media" for a in jobs))
        immediate,=[a for a in jobs if a.immediate_pre_oss]
        self.assertEqual(immediate.organization_name_as_found,"Fortune magazine")
        self.assertEqual(immediate.pre_oss_temporal_basis,"strongly_date_bounded")
        self.assertTrue(all(not a.last_civilian_pre_service for a in jobs))

    def test_levitines_studies_and_military_service_are_not_employment(self):
        students=[a for a in self.bundle.affiliations if a.relationship_type=="student"]
        self.assertEqual(len(students),2)
        self.assertTrue(all(a.employer_name_status is None for a in students))
        armies=[a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"]
        self.assertEqual({a.organization_name_as_found for a in armies},{"French Army","U.S. Army"})
        self.assertTrue(all(not a.immediate_pre_oss for a in armies))
        self.assertIn("Doug Farquhar",{s.author_creator for s in self.bundle.sources})
