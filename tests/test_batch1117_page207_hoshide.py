"""Do not conflate Hoshide's indexed name, supported jobs, or OSS sequence."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1117_page207_hoshide as hoshide


class HoshidePage207Tests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(hoshide.build())

    def test_replay_and_independently_bridged_name_variant(self):
        self.assertEqual(EvidenceBundle.model_validate_json(hoshide.OUTPUT.read_text()), self.bundle)
        person, = self.bundle.person_updates
        self.assertEqual(["Hideo Hoshide"], person.name_variants)
        self.assertIn("Hoshicle in the first-name column", person.identity_evidence)
        with hoshide.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decision, = list(csv.DictReader(stream))
        self.assertEqual((hoshide.CANDIDATE, "accepted"), (decision["target_id"], decision["decision"]))

    def test_earlier_employment_and_camp_editorial_role_remain_distinct(self):
        self.assertEqual({"employment", "professional_affiliation"}, {a.relationship_type for a in self.bundle.affiliations})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service and a.end_date is None
                            for a in self.bundle.affiliations))
        claim, = (c for c in self.bundle.claims if c.affiliation_key == hoshide.P+"camp-editorial")
        self.assertTrue({hoshide.P+"minidoka-may", hoshide.P+"minidoka-sept"} <= {x.source_key for x in claim.sources})
