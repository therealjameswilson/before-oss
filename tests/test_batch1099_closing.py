import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1099_page189_closing as batch
from scripts import generate_batch1099_page189_focused as focus
from scripts import generate_batch1099_page189_opening as opening


class Page189ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_artifacts_are_deterministic_and_exact_page_cohort(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(self.decisions, [(x["target_id"], x["decision"], x["rationale"]) for x in csv.DictReader(stream)])
        first = {int(a["key"].rsplit("-", 1)[-1]) for a in opening.build()[0]["research_attempts"]}
        existing = {15, 22, *focus.COHORT, *first}
        rows = [int(a.key.rsplit("-", 1)[-1]) for a in self.bundle.research_attempts]
        self.assertEqual(len(rows), 33)
        self.assertEqual(set(rows), set(range(1, 47)) - existing)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 33)
        for claim in self.bundle.claims:
            self.assertEqual(len(claim.sources), len({ref.source_key for ref in claim.sources}))

    def test_only_five_exact_code_mappings_become_qualified_occupations(self):
        checked = {entry[1]: entry[8] for entry in batch.ARMY if entry[7] is not None}
        self.assertEqual({a.person_id: a.occupation for a in self.bundle.affiliations}, checked)
        self.assertEqual(len(checked), 5)
        for a in self.bundle.affiliations:
            self.assertEqual((a.relationship_type, a.claim_confidence, a.publication_status),
                             ("unknown", "medium", "publish_qualified"))
            self.assertEqual(a.start_date, a.end_date)
            self.assertIsNone(a.organization_key)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        self.assertEqual(len([c for c in self.bundle.claims if c.publication_status == "withheld_low_confidence"]), 3)

    def test_unmapped_and_shared_field_do_not_produce_an_occupation(self):
        self.assertEqual(sum(status == "accepted" for _, status, _ in self.decisions), 6)
        statuses = {a.person_id: a.research_status for a in self.bundle.person_updates}
        self.assertEqual(statuses[batch.ARMY[-1][1]], "requires_archival_review")
        variant = next(c for c in self.bundle.claims if c.key.endswith("halloran-variant-review"))
        self.assertEqual(statuses[variant.person_id], "needs_identity_review")
        self.assertTrue(any("p. 213" in (src.locator_override or "") for src in variant.sources))
        self.assertNotIn(variant.person_id, {a.person_id for a in self.bundle.affiliations})
