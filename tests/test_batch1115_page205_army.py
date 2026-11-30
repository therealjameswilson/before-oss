"""Keep branch-level chronology and occupational codes separate from jobs."""

import csv
import unittest

from pydantic import ValidationError

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1115_page205_army as army


class Page205ArmyReviewTests(unittest.TestCase):
    def setUp(self):
        self.payload, self.decisions = army.build()
        self.bundle = EvidenceBundle.model_validate(self.payload)

    def test_replay_covers_fifteen_new_first_reviews_and_one_followup(self):
        expected = EvidenceBundle.model_validate_json(army.OUTPUT.read_text(encoding="utf-8"))
        self.assertEqual(expected, self.bundle)
        self.assertEqual(16, len({row.person_id for row in self.bundle.research_attempts}))
        self.assertEqual([(army.EARL, 16)],
                         [(row.person_id, row.attempt_number) for row in self.bundle.research_attempts if row.attempt_number != 1])
        with army.DECISIONS.open(encoding="utf-8", newline="") as file:
            review_rows = list(csv.DictReader(file))
        self.assertEqual(12, len(review_rows))
        self.assertEqual({"accepted": 8, "rejected": 2, "plausible": 2},
                         {state: sum(r["decision"] == state for r in review_rows) for state in ("accepted", "rejected", "plausible")})

    def test_army_branch_is_immediate_for_herder_only(self):
        military = [row for row in self.bundle.affiliations if row.relationship_type == "military_assignment"]
        self.assertEqual({army.HERCZEG, army.HERDER}, {row.person_id for row in military})
        herder, = (row for row in military if row.immediate_pre_oss)
        self.assertEqual((army.HERDER, "explicit_immediate"), (herder.person_id, herder.pre_oss_temporal_basis))
        self.assertIsNone(herder.end_date)
        self.assertFalse(any(row.last_civilian_pre_service or row.employer_name_status for row in self.bundle.affiliations))

    def test_occupations_never_supply_an_employer_and_conflicts_have_no_role(self):
        occupations = [row for row in self.bundle.affiliations if row.occupation]
        self.assertEqual(8, len(occupations))
        self.assertTrue(all(row.organization_key is None and row.relationship_type == "unknown" for row in occupations))
        historic = {row.person_id for row in occupations if row.pre_oss_temporal_basis == "documented_prewar"}
        self.assertEqual({army.HERCZEG, army.STANLEY, "1b5661e7-4d01-55ad-8b8c-466c92b68a20"}, historic)
        stanley, = (claim for claim in self.bundle.claims if claim.person_id == army.STANLEY)
        self.assertIn(army.P + "dpaa", {source.source_key for source in stanley.sources})
        held = {line.split("|")[1] for line in army.HOLDS.splitlines()} | set(army.HERRON_PAIR) | {army.HERRES}
        self.assertFalse(held & {row.person_id for row in self.bundle.affiliations})
        pair = [row for row in self.bundle.person_updates if row.person_id in army.HERRON_PAIR]
        self.assertEqual(2, len(pair))
        self.assertTrue(all(row.possible_duplicate_group == "p205-cathryn-kathryn-u-herron-b613" for row in pair))

    def test_duplicate_citation_links_fail_before_sqlite_write(self):
        refs = self.payload["claims"][0]["sources"]
        refs.append(dict(refs[0], locator_override="Another page in the same source"))
        with self.assertRaisesRegex(ValidationError, "combine the locators"):
            EvidenceBundle.model_validate(self.payload)
