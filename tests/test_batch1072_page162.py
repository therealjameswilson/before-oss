import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1072_page162_bundle import DECISIONS, OUTPUT, ROWS, build_bundle


class Page162Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_each_new_profile_has_one_attempt_and_updated_disposition(self):
        expected = {pid for pid, _, _ in ROWS.values()}
        self.assertEqual(len(self.bundle.research_attempts), 43)
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, expected)
        self.assertEqual({p.person_id for p in self.bundle.person_updates}, expected)
        self.assertFalse({14, 28, 44} & ROWS.keys())

    def test_archival_garnett_and_garoute_have_separate_temporal_assessments(self):
        garnett = [a for a in self.bundle.affiliations if a.person_id == ROWS[27][0]]
        self.assertEqual({a.relationship_type for a in garnett}, {"student", "military_assignment"})
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in garnett))
        garoute = ROWS[31][0]
        self.assertFalse(any(a.person_id == garoute for a in self.bundle.affiliations))
        self.assertEqual([c.claim_type for c in self.bundle.claims if c.person_id == garoute], ["identity"])

    def test_occupational_code_is_not_transferred_to_conflicting_or_unverified_file(self):
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            verdicts = list(csv.DictReader(handle))
        self.assertEqual(len(verdicts), 13)
        self.assertEqual(sum(row["decision"] == "conflicting" for row in verdicts), 3)
        self.assertEqual(sum(row["decision"] == "plausible" for row in verdicts), 3)
        excluded = {ROWS[row][0] for row in (2, 12, 17, 21, 36, 40, 46)}
        self.assertTrue(excluded.isdisjoint(a.person_id for a in self.bundle.affiliations))
        mechanic = next(c for c in self.bundle.claims if c.person_id == ROWS[20][0])
        self.assertTrue(any(ref.source_key.endswith("directory") for ref in mechanic.sources))
        self.assertTrue(any("583" in (ref.locator_override or "") for ref in mechanic.sources))
