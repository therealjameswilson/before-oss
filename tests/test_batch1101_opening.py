import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1101_page191_opening as batch


class Page191OpeningTests(unittest.TestCase):
    def setUp(self):
        payload, self.decisions = batch.build()
        self.bundle = EvidenceBundle.model_validate(payload)
        self.assertEqual(json.loads(batch.OUTPUT.read_text(encoding="utf-8")), payload)

    def test_exact_rows_and_recorded_decisions(self):
        self.assertEqual({a.key.rsplit("-", 1)[1] for a in self.bundle.research_attempts},
                         {"1", "4", "9", "11", "13", "17", "18", "23", "24", "26", "27", "31", "32", "33", "34", "39"})
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(self.decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)])
        self.assertEqual(len({cid for cid, _, _ in self.decisions}), 15)
        self.assertEqual(sum(status == "accepted" for _, status, _ in self.decisions), 13)

    def test_qualified_civilian_categories_do_not_infer_employers(self):
        affiliations = self.bundle.affiliations
        self.assertEqual(len(affiliations), 13)
        self.assertEqual(sum(a.relationship_type == "student" for a in affiliations), 2)
        self.assertTrue(all(a.relationship_type in {"unknown", "student"} and a.organization_key is None
                            and a.publication_status == "publish_qualified" and not a.immediate_pre_oss
                            and not a.last_civilian_pre_service for a in affiliations))
        withheld = {p[1] for p in batch.OPEN}
        self.assertTrue(withheld.isdisjoint(a.person_id for a in affiliations))
        station = next(a for a in affiliations if a.key.endswith("-23"))
        self.assertEqual(station.role_title, "filling station or parking lot attendant")
        self.assertFalse(station.organization_name_as_found)

    def test_mission_roster_is_identity_context_only(self):
        claim = next(c for c in self.bundle.claims if c.key.endswith("-army-34"))
        source = next(s for s in claim.sources if s.source_key.endswith("-hanchulak-roster"))
        self.assertEqual(source.support_type, "context_only")
        self.assertIn("not prove a pre-OSS medical occupation", claim.evidence_paraphrase)

    def test_both_original_spellings_are_cited_with_one_index_source(self):
        claim = next(c for c in self.bundle.claims if c.key.endswith("-variant-9"))
        self.assertEqual(len(claim.sources), 1)
        self.assertIn("rows 9 and 23", claim.sources[0].locator_override)
