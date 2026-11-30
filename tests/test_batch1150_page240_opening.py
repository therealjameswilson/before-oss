import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1150_page240_opening import KANT, KAPP, OUT, P, build


class Page240OpeningTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(build())
        self.affiliations = {a.key.removeprefix(P): a for a in self.bundle.affiliations}
        self.claims = {c.key.removeprefix(P): c for c in self.bundle.claims}

    def test_reviewed_rows_and_reproducible_bundle(self):
        self.assertEqual(build(), json.loads(OUT.read_text(encoding="utf-8")))
        self.assertEqual({KANT, KAPP}, {u.person_id for u in self.bundle.person_updates})
        self.assertEqual({KANT, KAPP}, {a.person_id for a in self.bundle.research_attempts})
        self.assertTrue(all(a.sources_reviewed >= 5 for a in self.bundle.research_attempts))

    def test_verified_practices_and_conflicting_miami_job(self):
        for key, year in (("thompson", "1937"), ("gitberg", "1938"), ("carlson", "1939")):
            item = self.affiliations[key]
            self.assertEqual(("employment", "named", year, "high"),
                             (item.relationship_type, item.employer_name_status, item.start_date, item.claim_confidence))
            self.assertFalse(item.immediate_pre_oss or item.last_civilian_pre_service)
        disputed = self.affiliations["steward"]
        self.assertEqual("conflicting", disputed.publication_status)
        self.assertIsNone(disputed.start_date)
        self.assertEqual({"supports", "contradicts", "context_only"},
                         {s.support_type for s in self.claims["steward-claim"].sources})

    def test_navy_education_and_armory_are_not_employers(self):
        for key, relation in (("navy", "military_assignment"), ("syracuse", "student"),
                              ("armory", "professional_affiliation")):
            self.assertEqual(relation, self.affiliations[key].relationship_type)
            self.assertIsNone(self.affiliations[key].employer_name_status)
        self.assertEqual("1942", self.affiliations["navy"].start_date)
        self.assertFalse(self.affiliations["navy"].immediate_pre_oss)

    def test_pre_exile_trade_and_union_membership_are_distinct(self):
        self.assertIsNone(self.affiliations["trade"].organization_key)
        self.assertEqual("occupation", self.claims["trade-claim"].claim_type)
        for key in ("isk", "dmv"):
            self.assertEqual("professional_affiliation", self.affiliations[key].relationship_type)
        self.assertFalse(any(a.relationship_type == "employment" for a in self.bundle.affiliations if a.person_id == KAPP))
