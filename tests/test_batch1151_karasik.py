import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1151_karasik import OUT, P, build


class KarasikTests(unittest.TestCase):
    def test_last_civilian_employer_not_immediate_transfer(self):
        raw = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        bundle = EvidenceBundle.model_validate(raw)
        by_key = {a.key.removeprefix(P): a for a in bundle.affiliations}
        self.assertEqual(["justice-career"], [key for key, a in by_key.items() if a.last_civilian_pre_service])
        self.assertFalse(any(a.immediate_pre_oss for a in by_key.values()))
        self.assertEqual("employment", by_key["justice-career"].relationship_type)
        self.assertIsNone(by_key["justice-career"].end_date)
        self.assertEqual("military_assignment", by_key["army-entry"].relationship_type)
        self.assertEqual("professional_affiliation", by_key["story-sales"].relationship_type)
        self.assertEqual("publish_qualified", by_key["roxy-work"].publication_status)
        self.assertEqual(2, sum(a.relationship_type=="student" for a in by_key.values()))
