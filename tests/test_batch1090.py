import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1090_greenawalt_bundle as greenawalt
from scripts import generate_batch1090_opening_bundle as opening
from scripts import generate_batch1090_page180_bundle as closing


class Page180ClosingTest(unittest.TestCase):
    def setUp(self):
        raw = closing.build_bundle()
        self.assertEqual(raw, json.loads(closing.OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_all_46_printed_rows_have_separate_first_reviews(self):
        reviewed = [a for module in (opening, greenawalt, closing) for a in module.build_bundle()["research_attempts"]]
        self.assertEqual({int(r["key"].rsplit("-", 1)[1]) for r in reviewed}, set(range(1, 47)))
        self.assertEqual(len({r["person_id"] for r in reviewed}), 46)
        self.assertTrue(all(r["attempt_number"] == 1 for r in reviewed))

    def test_only_two_wartime_occupations_are_published(self):
        self.assertEqual({a.role_title for a in self.bundle.affiliations}, {row[8] for row in closing.ARMY if row[8] is not None})
        for a in self.bundle.affiliations:
            self.assertEqual(a.relationship_type, "unknown")
            self.assertEqual(a.publication_status, "publish_qualified")
            self.assertIsNone(a.organization_key)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        (greer,) = [p for p in self.bundle.person_updates if p.person_id == closing.GREER]
        self.assertEqual(greer.research_status, "needs_temporal_review")
        self.assertFalse(any(c.person_id == closing.GREER for c in self.bundle.claims))

    def test_roster_evidence_does_not_imply_a_predecessor(self):
        private = [c for c in self.bundle.claims if c.publication_status == "withheld_low_confidence"]
        self.assertEqual({p.person_id for p in private}, {r[1] for r in closing.ROSTER})
        self.assertTrue(all(c.claim_type == "identity" and len(c.sources) == 2 for c in private))
        self.assertFalse({a.person_id for a in self.bundle.affiliations} & {c.person_id for c in private})

    def test_army_decisions_replay_and_filing_descriptors_are_unmodified(self):
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual({r["target_id"] for r in decisions}, {r[4] for r in closing.ARMY})
        self.assertTrue(all("accepted" == r["decision"] for r in decisions))
        (greffi,) = [a for a in self.bundle.research_attempts if '"Pierre Greffi"' in a.query_text]
        self.assertIn("Civilian and Corsican", greffi.research_notes)
        self.assertEqual(len(self.bundle.research_attempts), 34)
        self.assertEqual(Counter(u.research_status for u in self.bundle.person_updates)["occupation_only_found"], 2)
