import csv
import json
import re
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1094_page184_closing as closing
from scripts import generate_batch1094_page184_opening as opening


class Page184ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(closing.build_bundle())

    def test_reproducible_first_review_coverage(self):
        self.assertEqual(closing.build_bundle(), json.loads(closing.OUTPUT.read_text(encoding="utf-8")))
        attempts = self.bundle.research_attempts
        self.assertEqual(len({item.person_id for item in attempts}), 35)
        expected = {int(re.search(r"184/(\d+):", item.query_text)[1]) for item in attempts}
        opened = {int(re.search(r"184/(\d+):", item["query_text"])[1]) for item in opening.build_bundle()["research_attempts"]}
        self.assertFalse(expected & opened)
        self.assertEqual(expected | opened | {25}, set(range(1, 47)))

    def test_guarino_is_military_not_an_employer(self):
        immediate, = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual(immediate.person_id, closing.GUARINO)
        self.assertEqual(immediate.relationship_type, "military_assignment")
        self.assertEqual(immediate.end_date, "1944-03-22")
        self.assertIsNone(immediate.organization_key)  # No invented numbered unit or merged generic center.
        self.assertFalse(any(a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_petroleum_group_and_lubrication_are_distinct_and_unnamed(self):
        aff = {a.person_id: a for a in self.bundle.affiliations}
        self.assertEqual(aff[closing.GRUNSSTROM].occupation, "petroleum production")
        self.assertEqual(aff[closing.GUBA].occupation, "oiler of machinery")
        self.assertTrue(all(a.relationship_type != "employment" for a in self.bundle.affiliations))
        self.assertEqual({aff[person].organization_name_as_found for person in (closing.GRUNSSTROM, closing.GUBA)}, {None})

    def test_conflicts_keep_no_unsourced_school_or_employer(self):
        ids = {closing.GRULL, closing.GRUSHKIN}
        self.assertEqual({c.person_id for c in self.bundle.claims if c.publication_status == "conflicting"}, ids)
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(sum(item["decision"] == "conflicting" for item in decisions), 2)
        self.assertEqual(sum(item["decision"] == "accepted" for item in decisions), 8)
        self.assertTrue(all(a.relationship_type != "student" for a in self.bundle.affiliations if a.person_id in ids))
        lead, = [c for c in self.bundle.claims if c.person_id == closing.GUENARD]
        self.assertEqual(lead.publication_status, "withheld_low_confidence")
