"""Regression tests for the page 202 evidence limits and import formats."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import (
    generate_batch1112_page202_army as army,
    generate_batch1112_page202_careers as careers,
    generate_batch1112_page202_opening as opening,
)


class Page202ResearchTests(unittest.TestCase):
    def setUp(self):
        self.army = EvidenceBundle.model_validate(army.build()[0])
        self.careers = EvidenceBundle.model_validate(careers.build())

    def test_saved_bundles_replay_and_cover_twenty_unique_first_reviews(self):
        for module, bundle in ((army, self.army), (careers, self.careers)):
            self.assertEqual(bundle, EvidenceBundle.model_validate_json(module.OUTPUT.read_text(encoding="utf-8")))
        attempts = self.army.research_attempts + self.careers.research_attempts
        self.assertEqual((20, 20), (len(attempts), len({attempt.person_id for attempt in attempts})))
        self.assertTrue(all(a.attempt_number == 1 for a in attempts))
        self.assertTrue({a.person_id for a in attempts}.isdisjoint(
            a["person_id"] for a in opening.build()["research_attempts"]))

    def test_candidate_dispositions_do_not_publish_the_probable_name(self):
        with army.DECISIONS.open(newline="", encoding="utf-8") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual((16, 16), (len(decisions), len({row["target_id"] for row in decisions})))
        self.assertEqual(1, sum(row["decision"] == "probable" for row in decisions))
        helinski = next(c for c in self.army.claims if c.key == army.P+"34")
        self.assertEqual(("low", "withheld_low_confidence", None),
                         (helinski.claim_confidence, helinski.publication_status, helinski.affiliation_key))
        self.assertFalse(next(p for p in self.army.person_updates if p.person_id == helinski.person_id).name_variants)

    def test_historic_shoe_shop_is_not_assigned_to_1944_army_record(self):
        actual = [a for a in self.army.affiliations if a.person_id == army.SHOP]
        self.assertEqual(2, len(actual))
        job = next(a for a in actual if a.relationship_type == "employment")
        self.assertEqual(("Villa Heights Shoe Shop", "high", None, None),
                         (job.organization_name_as_found, job.claim_confidence, job.start_date, job.end_date))
        trade = next(a for a in actual if a.relationship_type == "unknown")
        self.assertEqual(("1944-03-17", None, "temporal_relation_uncertain"),
                         (trade.start_date, trade.organization_key, trade.pre_oss_temporal_basis))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in actual))

    def test_keeps_second_hemming_filing_free_of_namesake_occupation(self):
        linked = [p for p in self.army.person_updates if p.possible_duplicate_group == army.HEMMING_GROUP]
        self.assertEqual(2, len(linked))
        self.assertNotEqual(linked[0].person_id, linked[1].person_id)
        self.assertFalse(any(a.person_id == army.HEMMING_OTHER for a in self.army.affiliations))
        self.assertTrue(all(len({s.source_key for s in c.sources}) == len(c.sources) for c in self.army.claims))

    def test_law_student_and_occupation_are_not_named_employers(self):
        roles = [a for a in self.careers.affiliations if a.person_id == careers.HELLIWELL]
        self.assertEqual({"student", "unknown"}, {a.relationship_type for a in roles})
        self.assertTrue(all(a.employer_name_status is None for a in roles))
        advisor, = [c for c in self.careers.claims if c.person_id == careers.HELFRICH]
        self.assertEqual(("withheld_low_confidence", None), (advisor.publication_status, advisor.affiliation_key))
        earlier, = [a for a in self.careers.affiliations if a.person_id == careers.HELGESEN]
        self.assertEqual(("Johan O. Helgesen", "employment", "high"),
                         (earlier.organization_name_as_found, earlier.relationship_type, earlier.claim_confidence))
        self.assertFalse(earlier.immediate_pre_oss or earlier.last_civilian_pre_service)
