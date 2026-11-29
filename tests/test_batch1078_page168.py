import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1078_page168_bundle import ARMY, DECISIONS, OUTPUT, ROWS, build_bundle


class Page168Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_page_rows_and_follow_up(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {34, 44, 46})
        self.assertEqual(len(self.bundle.person_updates), 43)
        self.assertEqual(Counter(a.attempt_number for a in self.bundle.research_attempts), {1: 42, 16: 1})
        self.assertEqual({a.person_id for a in self.bundle.research_attempts}, {r[0] for r in ROWS.values()})

    def test_army_categories_never_become_named_employers(self):
        fields = [a for a in self.bundle.affiliations if a.date_precision == "Army-entry observation only"]
        self.assertEqual({a.person_id for a in fields}, {ROWS[n][0] for n in ARMY})
        self.assertTrue(all(a.organization_key is None and a.employer_name_status is None for a in fields))
        self.assertEqual({a.person_id for a in fields if a.relationship_type == "student"},
                         {ROWS[n][0] for n in (3, 22)})
        with DECISIONS.open(encoding="utf-8", newline="") as file:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(file)), {"accepted": 12, "conflicting": 1})

    def test_only_confirmed_names_receive_narrow_historical_relationships(self):
        affiliations = {a.person_id: a for a in self.bundle.affiliations if a.organization_key is not None}
        self.assertEqual({id for id, a in affiliations.items() if a.relationship_type == "employment"},
                         {ROWS[28][0], ROWS[39][0]})
        self.assertEqual(affiliations[ROWS[30][0]].relationship_type, "professional_affiliation")
        self.assertEqual(affiliations[ROWS[30][0]].organization_name_as_found, "Donovan, Leisure, Newton and Lombard")
        self.assertEqual(affiliations[ROWS[32][0]].relationship_type, "government_assignment")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_ambiguous_and_conflicting_rows_do_not_inherit_affiliations(self):
        excluded = {ROWS[n][0] for n in (7, 9, 18, 21, 41, 42, 45)}
        self.assertTrue(excluded.isdisjoint(a.person_id for a in self.bundle.affiliations))
        conflicts = {u.person_id for u in self.bundle.person_updates if u.identity_status == "conflicting"}
        self.assertEqual(conflicts, {ROWS[n][0] for n in (7, 41, 42)})

    def test_signed_claims_have_sources_without_copied_personal_fields(self):
        for claim in self.bundle.claims:
            self.assertTrue(any(s.support_type == "supports" for s in claim.sources))
            self.assertIsNone(claim.evidence_excerpt)
            self.assertEqual(len(claim.sources), len({s.source_key for s in claim.sources}))
