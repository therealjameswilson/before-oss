import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1145_page235_documentary import BETTY, FRANK, GEORGE, OUT, build
from scripts.generate_batch1145_page235_pathway import OUT as PATHWAY, build as build_pathway


class Page235DocumentaryTests(unittest.TestCase):
    def test_serializable_case_outcomes_and_conflict_exclusion(self):
        bundle, decisions = build()
        EvidenceBundle.model_validate(bundle)
        self.assertEqual(json.loads(OUT.read_text(encoding="utf-8")), bundle)
        self.assertEqual(len(bundle["research_attempts"]), 11)
        self.assertCountEqual([d[1] for d in decisions], ["accepted", "conflicting", *(["probable"] * 4)])
        self.assertEqual({a["person_id"] for a in bundle["affiliations"]}, {BETTY, FRANK, GEORGE})
        self.assertEqual(len(bundle["claims"]), len(bundle["affiliations"]))
        self.assertTrue(all(any(s["support_type"] == "supports" for s in c["sources"]) for c in bundle["claims"]))

    def test_government_transfer_does_not_create_civilian_employer_or_false_end(self):
        bundle, _ = build()
        [coi] = [a for a in bundle["affiliations"] if a["person_id"] == BETTY]
        self.assertEqual(coi["organization_name_as_found"], "C.O.J.")
        self.assertEqual(coi["relationship_type"], "government_assignment")
        self.assertTrue(coi["immediate_pre_oss"])
        self.assertFalse(coi["last_civilian_pre_service"])
        self.assertNotIn("employer_name_status", coi)
        self.assertIsNone(coi["end_date"])

    def test_documented_jobs_not_conflated_with_immediate_or_last_civilian(self):
        bundle, _ = build()
        frank = [a for a in bundle["affiliations"] if a["person_id"] == FRANK]
        self.assertEqual(len(frank), 7)
        self.assertTrue(all(a["relationship_type"] == "employment" for a in frank))
        [unm] = [a for a in frank if a["organization_name_as_found"] == "University of New Mexico"]
        self.assertEqual(unm["start_date"], "1941-09")
        self.assertIsNone(unm["end_date"])
        george = [a for a in bundle["affiliations"] if a["person_id"] == GEORGE]
        self.assertCountEqual([a["relationship_type"] for a in george], ["employment", "professional_affiliation"])
        self.assertTrue(all(not a["immediate_pre_oss"] and not a["last_civilian_pre_service"] for a in frank + george))

    def test_geoffrey_jones_student_and_military_pathway(self):
        data = build_pathway()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(PATHWAY.read_text(encoding="utf-8")), data)
        military, student = data["affiliations"]
        self.assertEqual(military["relationship_type"], "military_assignment")
        self.assertTrue(military["immediate_pre_oss"])
        self.assertEqual(student["relationship_type"], "student")
        self.assertFalse(student["immediate_pre_oss"])
        self.assertFalse(student["last_civilian_pre_service"])
        self.assertTrue(any("leaves 95–97" in (s.get("locator") or "") for s in data["sources"]))


if __name__ == "__main__":
    unittest.main()
