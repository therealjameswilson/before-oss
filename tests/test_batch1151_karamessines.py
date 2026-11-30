import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1151_karamessines import OUT, P, build


class KaramessinesTests(unittest.TestCase):
    def test_county_army_and_education_are_separate(self):
        raw = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        bundle = EvidenceBundle.model_validate(raw)
        groups = {a.key.removeprefix(P): a for a in bundle.affiliations}
        self.assertEqual(["nyda"], [k for k,v in groups.items() if v.last_civilian_pre_service])
        self.assertEqual(["army"], [k for k,v in groups.items() if v.immediate_pre_oss])
        self.assertEqual("military_assignment", groups["army"].relationship_type)
        self.assertEqual(2, sum(a.relationship_type=="student" for a in groups.values()))
        self.assertEqual(["Thomas H. Karamessines"], bundle.person_updates[0].name_variants)
        self.assertIn("Thoams", bundle.person_updates[0].identity_evidence)
        self.assertEqual("1978-09-08", next(s.publication_record_date for s in bundle.sources if s.key==P+"obit"))
