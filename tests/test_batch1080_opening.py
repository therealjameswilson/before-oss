import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1080_army_opening_bundle as army
from scripts import generate_batch1080_opening_bundle as opening


class Page170OpeningTest(unittest.TestCase):
    def test_qualified_norwegian_employment_and_sports_affiliation(self):
        raw = opening.build_bundle()
        self.assertEqual(raw, json.loads(opening.OUTPUT.read_bytes()))
        cohort = EvidenceBundle.model_validate(raw)
        employment, = [a for a in cohort.affiliations if a.relationship_type == "employment"]
        self.assertEqual((employment.organization_name_as_found, employment.claim_confidence, employment.identity_confidence),
                         ("Arbeiderbladet", "medium", "probable"))
        team, = [a for a in cohort.affiliations if a.organization_key == "team"]
        self.assertEqual(team.relationship_type, "professional_affiliation")
        self.assertIsNone(team.employer_name_status)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in cohort.affiliations))

    def test_army_outcomes_distinguish_identity_and_occupation(self):
        raw = army.build_bundle()
        self.assertEqual(raw, json.loads(army.OUTPUT.read_bytes()))
        cohort = EvidenceBundle.model_validate(raw)
        self.assertEqual(len(cohort.research_attempts), 9)
        self.assertEqual(len(cohort.affiliations), 7)
        self.assertTrue(all(a.relationship_type == "unknown" and not a.organization_key and not a.employer_name_status
                            for a in cohort.affiliations))
        no_aff = {r[1] for r in army.ROWS if r[0] in (44, 45)}
        self.assertTrue(no_aff.isdisjoint(a.person_id for a in cohort.affiliations))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 8, "plausible": 1})
