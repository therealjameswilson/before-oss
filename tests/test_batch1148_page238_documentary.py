import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1148_arthur_kahn import OUT as KAHN, build as kahn
from scripts.generate_batch1148_page238_army import OUT as ARMY, build as army
from scripts.generate_batch1148_page238_identity_holds import OUT as HELD, build as held


class Page238DocumentaryTests(unittest.TestCase):
    def validate_saved(self, data, path):
        self.assertEqual(data, json.loads(path.read_text(encoding="utf-8")))
        return EvidenceBundle.model_validate(data)

    def test_exact_comparisons_neither_merge_the_solomons_nor_name_an_employer(self):
        data, decisions = army()
        bundle = self.validate_saved(data, ARMY)
        self.assertEqual(len(bundle.research_attempts), 10)
        self.assertEqual(len(decisions), 9)
        self.assertEqual([d[1] for d in decisions].count("conflicting"), 2)
        conflicts = {p.person_id for p in bundle.person_updates if p.identity_status == "conflicting"}
        self.assertEqual(len(conflicts), 2)
        self.assertFalse({a.person_id for a in bundle.affiliations} & conflicts)
        self.assertEqual(len(bundle.affiliations), 6)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in bundle.affiliations))
        mineral, = [a for a in bundle.affiliations if (a.occupation or "").startswith("Mineral extraction")]
        self.assertIsNone(mineral.organization_key)
        self.assertEqual(mineral.pre_oss_temporal_basis, "temporal_relation_uncertain")
        military, = [a for a in bundle.affiliations if a.relationship_type == "military_assignment"]
        self.assertIsNone(military.occupation)
        self.assertEqual(military.publication_status, "publish_qualified")

    def test_school_and_research_are_preserved_without_asserting_who_paid_kahn(self):
        bundle = self.validate_saved(kahn(), KAHN)
        school, student, researcher = bundle.affiliations
        self.assertEqual((school.relationship_type, school.employer_name_status), ("employment", "unnamed"))
        self.assertIsNone(school.organization_key)
        self.assertEqual(student.relationship_type, "student")
        self.assertEqual(researcher.relationship_type, "professional_affiliation")
        self.assertEqual(researcher.publication_status, "publish_qualified")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in bundle.affiliations))

    def test_plausible_variants_and_institutional_leads_remain_separate(self):
        bundle = self.validate_saved(held(), HELD)
        self.assertEqual(len({p.person_id for p in bundle.person_updates}), 4)
        self.assertFalse(bundle.affiliations or bundle.claims)
        self.assertTrue(all(p.research_status == "needs_identity_review" for p in bundle.person_updates))
        attempts = [a for a in bundle.research_attempts if "Jurisic" in a.query_text]
        self.assertEqual(len(attempts), 2)
        self.assertNotEqual(attempts[0].person_id, attempts[1].person_id)
