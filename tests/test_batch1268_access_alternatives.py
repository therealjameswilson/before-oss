from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class AccessAlternativesTests(unittest.TestCase):
    def test_occupations_army_records_and_census_work_stay_distinct(self):
        path=Path(__file__).resolve().parents[1] / "research/evidence-access-alternatives_batch-1268_2026-12-01.json"
        bundle=EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
        self.assertEqual(len(bundle.person_updates),19)
        self.assertEqual(len(bundle.research_attempts),19)
        self.assertEqual(len(bundle.affiliations),21)
        self.assertEqual(len(bundle.claims),21)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in bundle.affiliations))
        army=[a for a in bundle.affiliations if a.relationship_type=="military_assignment"]
        self.assertEqual(len(army),5)
        self.assertTrue(all(a.start_date < "1942-06-13" and a.organization_name_as_found=="U.S. Army" for a in army))
        late=[a for a in bundle.affiliations if a.pre_oss_temporal_basis=="temporal_relation_uncertain"]
        self.assertEqual(len(late),11)
        self.assertTrue(all(a.publication_status=="publish_qualified" and not a.organization_key for a in late))
        carpenter,=[a for a in bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual(carpenter.role_title,"Carpenter in building construction")
        self.assertEqual(carpenter.identity_confidence,"probable")
        self.assertEqual(carpenter.employer_name_status,"unnamed")
        self.assertIsNone(carpenter.organization_key)
        self.assertTrue(any("sheet 5A, line 14" in (s.locator or "") for s in bundle.sources))


if __name__=="__main__":
    unittest.main()
