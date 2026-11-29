import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1071_opening_bundle import OUTPUT, PID, build_bundle


class Batch1071OpeningTest(unittest.TestCase):
    def test_allied_roles_are_not_misclassified_as_employment_or_oss_entry(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual({a.person_id for a in bundle.affiliations}, {PID})
        self.assertEqual(len(bundle.affiliations), 3)
        self.assertEqual({a.relationship_type for a in bundle.affiliations}, {"military_assignment"})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in bundle.affiliations))
        chief = next(a for a in bundle.affiliations if a.role_title == "head of the Second Department")
        self.assertEqual(chief.start_date, "1941-11-05")
        self.assertEqual(chief.end_date, "1946-01")
        self.assertEqual(bundle.person_updates[0].research_status, "requires_archival_review")
        self.assertTrue(all(any(ref.source_key.endswith("-paduszek") for ref in c.sources)
                            for c in bundle.claims))
