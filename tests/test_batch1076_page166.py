import csv
import json
import unittest
from collections import Counter
from uuid import UUID

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1076_page166_bundle import ARMY, DECISIONS, OUTPUT, ROWS, build_bundle


class Page166Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_first_attempts_preserve_all_preexisting_outcomes(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {9, 10, 31, 46})
        attempted = {a.person_id for a in self.bundle.research_attempts}
        self.assertEqual(attempted, {str(UUID(r[0])) for r in ROWS.values()})
        self.assertEqual(attempted, {u.person_id for u in self.bundle.person_updates})
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_ambiguous_or_conflicting_army_fields_do_not_publish_occupations(self):
        with DECISIONS.open(encoding="utf-8", newline="") as handle:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(handle)),
                             {"accepted": 6, "plausible": 5, "conflicting": 2})
        army_affiliations = [a for a in self.bundle.affiliations if a.date_precision == "Army-entry observation only"]
        self.assertEqual({a.person_id for a in army_affiliations}, {ROWS[n][0] for n in ARMY})
        self.assertTrue(all(a.organization_key is None and a.claim_confidence == "medium" for a in army_affiliations))
        self.assertTrue({ROWS[n][0] for n in (2, 3, 4, 7, 13, 17, 21, 28, 30, 35, 37)}.isdisjoint(
            a.person_id for a in self.bundle.affiliations))

    def test_school_is_not_employer_and_gershoy_employment_is_qualified(self):
        study = [a for a in self.bundle.affiliations if a.organization_key in {"queens", "san-diego-teachers"}]
        self.assertEqual(len(study), 2)
        self.assertTrue(all(a.relationship_type == "student" and a.employer_name_status is None for a in study))
        employer, = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertEqual((employer.person_id, employer.organization_key), (ROWS[32][0], "sarah-lawrence"))
        self.assertEqual((employer.claim_confidence, employer.publication_status), ("medium", "publish_qualified"))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_public_claims_have_unique_supporting_sources(self):
        for claim in self.bundle.claims:
            self.assertTrue(any(s.support_type == "supports" for s in claim.sources))
            self.assertEqual(len({s.source_key for s in claim.sources}), len(claim.sources))
