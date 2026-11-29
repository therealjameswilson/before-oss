import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1097_page187_opening as batch


class Page187OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(batch.build_bundle())

    def test_reproducible_six_distinct_reviews_and_five_decisions(self):
        self.assertEqual(batch.build_bundle(), json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len({item.person_id for item in self.bundle.research_attempts}), 6)
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual({row["target_id"] for row in decisions if row["decision"] == "conflicting"}, {batch.HAHM_CANDIDATE})
        self.assertEqual({row["target_id"] for row in decisions if row["decision"] == "accepted"}, {item[4] for item in batch.ARMY})

    def test_occupations_do_not_become_named_employers(self):
        affiliations = self.bundle.affiliations
        self.assertFalse(any(a.organization_key or a.organization_name_as_found or a.immediate_pre_oss or a.last_civilian_pre_service for a in affiliations))
        self.assertTrue(all(a.relationship_type == "unknown" and a.publication_status == "publish_qualified" for a in affiliations))
        self.assertEqual({a.occupation for a in affiliations if a.person_id == batch.HAHM}, {"defense attorney", "Methodist clergyman"})
        self.assertEqual({a.occupation for a in affiliations if a.person_id == batch.HACK}, {"petroleum production"})

    def test_insecure_lead_and_conflicting_army_record_remain_distinct(self):
        lead, = [c for c in self.bundle.claims if c.person_id == batch.HAGA]
        self.assertEqual(lead.publication_status, "withheld_low_confidence")
        conflict, = [c for c in self.bundle.claims if c.claim_confidence == "conflicting"]
        self.assertEqual(conflict.person_id, batch.HAHM)
        self.assertIn("Hahn", conflict.claim_text)
