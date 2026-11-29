import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1086_opening_bundle as opening
from scripts import generate_batch1086_page176_bundle as review


class Page176ReviewTest(unittest.TestCase):
    def setUp(self):
        raw = review.build_bundle()
        self.assertEqual(raw, json.loads(review.OUTPUT.read_bytes()))
        self.batch = EvidenceBundle.model_validate(raw)

    def test_closing_attempts_are_distinct_and_gotthard_is_a_followup(self):
        people = {a.person_id for a in self.batch.research_attempts}
        self.assertEqual(len(people), 35)
        self.assertTrue(people.isdisjoint(a["person_id"] for a in opening.build_bundle()["research_attempts"]))
        self.assertEqual(Counter(a.attempt_number for a in self.batch.research_attempts), {1: 34, 14: 1})
        self.assertEqual(Counter(p.research_status for p in self.batch.person_updates),
                         {"needs_identity_review": 19, "requires_archival_review": 14, "occupation_only_found": 1,
                          "documented_prewar_employer_found": 1})

    def test_gould_relationships_remain_separate(self):
        roles = {a.organization_key: a for a in self.batch.affiliations if a.person_id == review.JOSEPH}
        self.assertEqual({key: a.relationship_type for key, a in roles.items()},
                         {"army": "military_assignment", "ua": "employment", "guild": "professional_affiliation", "columbia": "student"})
        self.assertTrue(roles["army"].immediate_pre_oss)
        self.assertTrue(all(not a.last_civilian_pre_service and (key == "army" or not a.immediate_pre_oss)
                            for key, a in roles.items()))
        self.assertEqual(roles["ua"].employer_name_status, "named")
        self.assertIsNone(roles["guild"].employer_name_status)

    def test_army_and_foreign_leads_do_not_become_employers(self):
        nick, = [a for a in self.batch.affiliations if a.person_id == review.NICHOLAS]
        self.assertEqual((nick.organization_key, nick.relationship_type, nick.claim_confidence), (None, "student", "medium"))
        charles, = [c for c in self.batch.claims if c.person_id == review.GOTSCHALL]
        self.assertEqual(charles.claim_type, "identity")
        self.assertIsNone(charles.affiliation_key)
        withheld = {"0521e9e9-220b-5689-9aaa-19a1badce906", "3b7f0a44-409d-5f38-a67c-ab7b37010bd4",
                    "c2ced3b7-37d8-5dd0-8ec8-65427ce73caa"}
        self.assertTrue(withheld.isdisjoint(c.person_id for c in self.batch.claims))
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(Counter(row["decision"] for row in csv.DictReader(stream)), {"accepted": 2, "rejected": 1})
