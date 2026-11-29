import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1081_opening_bundle as opening


class Page171OpeningTest(unittest.TestCase):
    def test_replay_and_publication_boundaries(self):
        data = opening.build_bundle()
        self.assertEqual(data, json.loads(opening.OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(data)
        self.assertEqual(len({attempt.person_id for attempt in bundle.research_attempts}), 7)
        academic = [a for a in bundle.affiliations if a.person_id == opening.GLEASON]
        self.assertEqual({(a.organization_name_as_found, a.last_civilian_pre_service) for a in academic},
                         {("Harvard University", False), ("Amherst College", True)})
        self.assertFalse(any(a.immediate_pre_oss for a in bundle.affiliations))
        self.assertFalse(any(a.person_id == opening.GLEYSTEEN for a in bundle.affiliations))
        army = [a for a in bundle.affiliations if a.person_id != opening.GLEASON]
        self.assertEqual(len(army), 5)
        self.assertTrue(all(a.relationship_type == "unknown" and a.publication_status == "publish_qualified"
                            and not a.organization_key for a in army))
        with opening.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
            self.assertEqual(len(decisions), 5)
            self.assertTrue(all(row["decision"] == "accepted" for row in decisions))
