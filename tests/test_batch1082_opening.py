import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1082_opening_bundle as opening


class Page172OpeningTest(unittest.TestCase):
    def test_stored_bundle_and_conservative_classification(self):
        raw = opening.build_bundle()
        self.assertEqual(raw, json.loads(opening.OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual(len({a.person_id for a in bundle.research_attempts}), 12)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertFalse(any(a.person_id == opening.GOILLOT for a in bundle.affiliations))
        glueck, = [a for a in bundle.affiliations if a.person_id == opening.GLUECK]
        self.assertEqual((glueck.identity_confidence, glueck.publication_status), ("probable", "publish_qualified"))
        goiran, = [a for a in bundle.affiliations if a.person_id == opening.GOIRAN]
        self.assertEqual(goiran.employer_name_status, "unnamed")
        self.assertIsNone(goiran.organization_key)
        army_people = {row[1] for row in opening.ARMY}
        army = [a for a in bundle.affiliations if a.person_id in army_people]
        self.assertEqual(len(army), 9)
        self.assertTrue(all(a.relationship_type == "unknown" and a.claim_confidence == "medium"
                            and a.organization_key is None for a in army))
        with opening.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len(decisions), 9)
        self.assertTrue(all(row["decision"] == "accepted" for row in decisions))
