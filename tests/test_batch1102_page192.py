import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1102_page192 as batch


class Page192RolesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.payload)

    def test_saved_first_dispositions_and_review_decisions_replay(self):
        self.assertEqual(json.loads(batch.OUTPUT.read_text(encoding="utf-8")), self.payload)
        attempts = self.bundle.research_attempts
        self.assertEqual({int(a.key.rsplit("-", 1)[1]) for a in attempts},
                         {1, 2, 4, 6, 7, 12, 14, 19, 21, 26, 28, 30, 31, 33, 34, 36, 37, 38, 44, 45})
        self.assertEqual(len({a.person_id for a in attempts}), 20)
        self.assertTrue(all(a.attempt_number == 1 and a.next_action for a in attempts))
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(self.decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)])
        self.assertEqual(len({cid for cid, _, _ in self.decisions}), 14)

    def test_only_named_paid_employer_is_bang_olufsen(self):
        affs = self.bundle.affiliations
        [employment] = [aff for aff in affs if aff.relationship_type == "employment"]
        self.assertEqual(employment.person_id, batch.DUUS)
        self.assertEqual(employment.organization_name_as_found, "Bang & Olufsen")
        self.assertEqual(employment.start_date, "1932")
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in affs))
        self.assertEqual({a.relationship_type for a in affs if a.person_id == batch.HANDY}, {"volunteer", "student"})
        [french] = [a for a in affs if a.person_id == batch.HANETON]
        self.assertEqual(french.relationship_type, "military_assignment")
        self.assertIsNone(french.employer_name_status)
        self.assertEqual({a.person_id for a in self.bundle.person_updates if a.commissioned_officer},
                         {batch.HANETON, batch.DUUS})

    def test_postwar_and_undefined_codes_are_never_projected_as_prewar_roles(self):
        by_slug = {a.key.removeprefix(batch.P): a for a in self.bundle.affiliations}
        for excluded in ("army-7", "army-12", "army-33"):
            self.assertNotIn(excluded, by_slug)
        self.assertEqual(len([s for s in by_slug if s.startswith("army-")]), 11)
        for key, affiliation in by_slug.items():
            if key.startswith("army-"):
                self.assertIsNone(affiliation.organization_key)
                self.assertEqual(affiliation.pre_oss_temporal_basis, "temporal_relation_uncertain")
                self.assertEqual(affiliation.publication_status, "publish_qualified")
        self.assertEqual(by_slug["army-14"].role_title, "construction occupation, not elsewhere classified")
        self.assertEqual(by_slug["army-30"].role_title, "railroad or carshop mechanic or repairer")
        self.assertEqual(by_slug["army-19"].relationship_type, "student")

    def test_duplicate_pair_and_norsk_hydro_remain_unassigned(self):
        withheld = {batch.KNUT, *batch.PALMERS}
        self.assertTrue(withheld.isdisjoint(a.person_id for a in self.bundle.affiliations))
        updates = {a.person_id: a for a in self.bundle.person_updates}
        for pid in batch.PALMERS:
            self.assertEqual(updates[pid].research_status, "needs_identity_review")
            self.assertEqual(updates[pid].identity_status, "ambiguous")
        [hanson] = [claim for claim in self.bundle.claims if claim.key.endswith("-army-45")]
        [wrong_id] = [s for s in hanson.sources if s.source_key.endswith("-hanson-order")]
        self.assertEqual(wrong_id.support_type, "context_only")
