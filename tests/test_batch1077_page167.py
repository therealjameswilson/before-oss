import csv
import json
import unittest
from collections import Counter
from uuid import UUID

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1077_page167_bundle import ARMY, DECISIONS, OUTPUT, ROWS, build_bundle


class Page167Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_only_the_45_unstarted_rows_get_first_attempts(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {25})
        expected = {str(UUID(row[0])) for row in ROWS.values()}
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, expected)
        self.assertEqual({u.person_id for u in self.bundle.person_updates}, expected)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_000_999_and_unresolved_army_variants_do_not_name_an_occupation(self):
        with DECISIONS.open(encoding="utf-8", newline="") as handle:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(handle)),
                             {"accepted": 17, "plausible": 1})
        obs = [a for a in self.bundle.affiliations if a.date_precision == "Army-entry observation only"]
        self.assertEqual({a.person_id for a in obs}, {ROWS[n][0] for n in ARMY})
        self.assertTrue(all(a.organization_key is None and a.employer_name_status is None for a in obs))
        self.assertTrue({ROWS[n][0] for n in (12, 17, 19, 29, 33, 34, 44, 46)}.isdisjoint(
            a.person_id for a in self.bundle.affiliations))
        self.assertNotIn("000", {code for _, code, _, _ in ARMY.values()})

    def test_ghecas_school_and_qualified_gevers_bank_are_not_conflated(self):
        student, = [a for a in self.bundle.affiliations if a.organization_key == "danbury-high"]
        job, = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertEqual((student.person_id, student.relationship_type), (ROWS[6][0], "student"))
        self.assertEqual((job.person_id, job.claim_confidence), (ROWS[1][0], "medium"))
        self.assertEqual(job.publication_status, "publish_qualified")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_all_public_claims_are_inspectably_cited(self):
        for c in self.bundle.claims:
            self.assertTrue(any(s.support_type == "supports" for s in c.sources))
            self.assertEqual(len(c.sources), len({s.source_key for s in c.sources}))
