import csv
import json
import re
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1095_page185_closing as closing
from scripts import generate_batch1095_page185_opening as opening


class Page185ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(closing.build_bundle())

    def test_reproducible_and_complete_page_without_merges(self):
        self.assertEqual(closing.build_bundle(), json.loads(closing.OUTPUT.read_text(encoding="utf-8")))
        items = self.bundle.research_attempts
        self.assertEqual(len({item.person_id for item in items}), 38)
        end_rows = {int(re.search(r"185/(\d+):", item.query_text)[1]) for item in items}
        start_rows = {int(re.search(r"185/(\d+):", item["query_text"])[1]) for item in opening.build_bundle()["research_attempts"]}
        self.assertFalse(end_rows & start_rows)
        self.assertEqual(end_rows | start_rows, set(range(1, 47)))

    def test_local_branches_and_civilian_work_remain_distinct(self):
        results = [item for item in self.bundle.affiliations if item.person_id == closing.ANDRE]
        self.assertEqual({item.organization_name_as_found for item in results}, {"génie puis transmissions", "BCRA d'Alger"})
        self.assertTrue(all(item.relationship_type == "military_assignment" for item in results))
        self.assertFalse(any(item.immediate_pre_oss or item.last_civilian_pre_service for item in self.bundle.affiliations))
        self.assertFalse(any(item.relationship_type == "employment" for item in self.bundle.affiliations))
        self.assertFalse(any(item.person_id in {closing.ALAIN, closing.LEEDS} for item in self.bundle.affiliations))

    def test_uncertainty_preserved_in_date_and_name_decisions(self):
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(sum(row["decision"] == "conflicting" for row in decisions), 2)
        self.assertEqual(sum(row["decision"] == "accepted" for row in decisions), 5)
        self.assertEqual({item.person_id for item in self.bundle.claims if item.publication_status == "conflicting"}, {closing.GUMM, closing.GUMMERS})
        not_aff = {pid for _, pid, _, _, _, _, _, role, *_ in closing.ARMY if role is None}
        self.assertFalse(not_aff & {item.person_id for item in self.bundle.affiliations})
        for pid in (closing.RENE, closing.RICHARD):
            self.assertTrue(all(a.publication_status == "publish_qualified" for a in self.bundle.affiliations if a.person_id == pid))
