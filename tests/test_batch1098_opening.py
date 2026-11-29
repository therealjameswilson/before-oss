import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1098_page188_opening as batch


class Page188OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_distinct_first_reviews_and_stable_decisions(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len({r.person_id for r in self.bundle.research_attempts}), 6)
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            actual = {(r["target_id"], r["decision"]) for r in csv.DictReader(stream)}
        self.assertEqual(actual, {(target, decision) for target, decision, _ in self.decisions})
        self.assertIn((batch.HALE_CANDIDATE, "conflicting"), actual)

    def test_dated_army_civilian_categories_do_not_infer_employers(self):
        self.assertEqual(len(self.bundle.affiliations), 5)
        for a in self.bundle.affiliations:
            self.assertFalse(a.employer_name_status or a.organization_key or a.immediate_pre_oss or a.last_civilian_pre_service)
            self.assertEqual((a.relationship_type, a.publication_status), ("unknown", "publish_qualified"))
        self.assertIn("withheld_low_confidence", {c.publication_status for c in self.bundle.claims if c.person_id == batch.HALDERMAN})
        self.assertNotIn(batch.HALE_PID, {a.person_id for a in self.bundle.affiliations})
