import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1099_page189_opening as batch


class Page189OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_exact_four_focused_rows_and_determinism(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({int(a.key.rsplit("-", 1)[-1]) for a in self.bundle.research_attempts}, {20, 29, 30, 44})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 4)
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual([(row["target_id"], row["decision"]) for row in csv.DictReader(stream)],
                             [(target, decision) for target, decision, _ in self.decisions])

    def test_named_jobs_are_separate_from_school_and_predecessor_agency(self):
        jobs = {a.person_id: a for a in self.bundle.affiliations if a.relationship_type == "employment"}
        self.assertEqual({key: a.organization_name_as_found for key, a in jobs.items()},
                         {batch.KAY: "WGAR", batch.HALPERIN: "University of Oklahoma"})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in jobs.values()))
        self.assertEqual([(a.person_id, a.relationship_type) for a in self.bundle.affiliations if a.immediate_pre_oss],
                         [(batch.HALPERIN, "government_assignment")])
        self.assertEqual([a.relationship_type for a in self.bundle.affiliations if a.person_id == batch.MORRIS], ["student", "student"])
        self.assertFalse(any(a.person_id == batch.THOMAS for a in self.bundle.affiliations))
