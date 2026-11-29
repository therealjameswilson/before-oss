import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1089_opening_bundle as opening
from scripts import generate_batch1089_page179_bundle as closing


class Page179ClosingTest(unittest.TestCase):
    def setUp(self):
        raw = closing.build_bundle()
        self.assertEqual(raw, json.loads(closing.OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_opening_and_closing_cover_all_46_separate_people(self):
        attempts = opening.build_bundle()["research_attempts"] + closing.build_bundle()["research_attempts"]
        self.assertEqual(len(attempts), 46)
        self.assertEqual(len({a["person_id"] for a in attempts}), 46)
        self.assertEqual({int(a["key"].rsplit("-", 1)[1]) for a in attempts}, set(range(1, 47)))
        self.assertTrue(all(a["attempt_number"] == 1 and a["completed_at"] for a in attempts))

    def test_army_categories_do_not_become_employment(self):
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len(decisions), 4)
        self.assertEqual({d["target_id"] for d in decisions}, {row[4] for row in closing.ARMY})
        for affiliation in self.bundle.affiliations:
            self.assertIsNone(affiliation.organization_key)
            self.assertEqual(affiliation.relationship_type, "unknown")
            self.assertEqual(affiliation.publication_status, "publish_qualified")
            self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)

    def test_promising_roster_leads_are_cited_but_withheld(self):
        private = [c for c in self.bundle.claims if c.publication_status == "withheld_low_confidence"]
        self.assertEqual({c.person_id for c in private}, {closing.GRDICH, closing.GRECO})
        self.assertTrue(all(c.claim_type == "identity" and c.affiliation_key is None for c in private))
        self.assertTrue(all(len(c.sources) == 2 for c in private))
        self.assertFalse({a.person_id for a in self.bundle.affiliations} & {closing.GRDICH, closing.GRECO})

    def test_one_sided_naval_note_does_not_resolve_duplicates(self):
        same_names = [a for a in self.bundle.research_attempts if '"Robert H. Green"' in a.query_text]
        self.assertEqual(len({a.person_id for a in same_names}), 2)
        self.assertTrue(all("USNR" in a.research_notes for a in same_names if a.research_notes))
        for update in self.bundle.person_updates:
            if update.person_id in {a.person_id for a in same_names}:
                self.assertEqual(update.identity_status, "ambiguous")
                self.assertEqual(update.research_status, "needs_identity_review")
        self.assertEqual(Counter(a.research_status for a in self.bundle.person_updates),
                         {"occupation_only_found": 4, "needs_identity_review": 19, "requires_archival_review": 12})
