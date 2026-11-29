import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1093_page183_opening as opening


class Page183OpeningTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = json.loads(opening.OUTPUT.read_bytes())
        if raw != opening.build_bundle():
            raise AssertionError("The opening batch must be reproducible")
        cls.bundle = EvidenceBundle.model_validate(raw)

    def test_thirteen_distinct_first_reviews_and_cited_observations(self):
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 13)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        self.assertEqual(len(self.bundle.affiliations), 12)
        self.assertEqual(sum(a.relationship_type == "student" for a in self.bundle.affiliations), 2)
        self.assertTrue(all(a.organization_key is None and a.claim_confidence == "medium" for a in self.bundle.affiliations))

    def test_variant_and_namesake_evidence_do_not_expand_chronology(self):
        harry, = [c for c in self.bundle.claims if c.person_id == opening.HARRY]
        self.assertIn("A-initial", harry.identity_match_assessment)
        self.assertTrue(any(r.source_key.endswith("-ohio") and r.support_type == "context_only" for r in harry.sources))
        kurt, = [c for c in self.bundle.claims if c.person_id == opening.KURT]
        self.assertEqual(kurt.publication_status, "withheld_low_confidence")
        self.assertFalse(any(a.person_id == opening.KURT for a in self.bundle.affiliations))

    def test_known_candidate_references_and_suffix_limit(self):
        with opening.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = {r["target_id"]: r["decision"] for r in csv.DictReader(stream)}
        self.assertEqual(decisions, {a[4]: "accepted" for a in opening.ARMY})
        self.assertEqual(len(decisions), 12)
        self.assertIn("e439aa59-e8ea-547d-beda-f7d2a65b1ecf", decisions)
        self.assertIn("0132e4d9-2dfc-5115-b76a-44893341c7b2", decisions)
        grodek, = [c for c in self.bundle.claims if c.person_id == opening.GRODEK]
        self.assertIn("does not give the indexed Jr.", grodek.identity_match_assessment)
