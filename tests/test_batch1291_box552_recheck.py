from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1291_box552_recheck import CARDS, CASES, FOODS_ID, GU_ID, NATIRBOV, OUT, POST, PURDUE


class Box552ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-", 1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def pid(self, row):
        return self.attempts[row].person_id

    def test_dispositions_and_unchanged_spelling(self):
        self.assertEqual(CARDS.keys() | CASES.keys() | {NATIRBOV}, self.attempts.keys())
        self.assertEqual(Counter(requires_archival_review=4, needs_identity_review=3,
                                 occupation_only_found=8, verified_employer_found=1),
                         Counter(p.research_status for p in self.people.values()))
        self.assertTrue(all(a.attempt_number == 2 for a in self.attempts.values()))
        self.assertTrue(all(u.personnel_file_reviewed is None for u in self.people.values()))
        self.assertIn("HE MAN", self.people[self.pid(24)].identity_evidence)
        self.assertIsNone(self.people[self.pid(24)].name_variants)

    def test_general_foods_is_explicit_immediate_and_not_an_inferred_service_predecessor(self):
        a, = [a for a in self.bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual(self.pid(NATIRBOV), a.person_id)
        self.assertEqual("General Foods Inc.", a.organization_name_as_found)
        orgs = {o.key:o for o in self.bundle.organizations}
        self.assertEqual(FOODS_ID, orgs[a.organization_key].organization_id)
        self.assertEqual("General Foods Corporation", orgs[a.organization_key].canonical_name)
        self.assertEqual("explicit_immediate", a.pre_oss_temporal_basis)
        self.assertTrue(a.immediate_pre_oss)
        self.assertFalse(a.last_civilian_pre_service)
        self.assertEqual("high", a.claim_confidence)
        self.assertIsNone(a.start_date)
        self.assertIsNone(a.end_date)
        source_map = {s.key:s.stable_url for s in self.bundle.sources}
        claim, = [c for c in self.bundle.claims if c.affiliation_key==a.key]
        self.assertEqual({POST}, {source_map[s.source_key] for s in claim.sources if s.support_type=="supports"})
        self.assertIn(PURDUE, {source_map[s.source_key] for s in claim.sources if s.support_type=="context_only"})

    def test_georgetown_and_unnamed_card_statuses_remain_qualified(self):
        school, = [a for a in self.bundle.affiliations if a.person_id==self.pid(NATIRBOV)
                   and a.relationship_type=="student"]
        orgs = {o.key:o.organization_id for o in self.bundle.organizations}
        self.assertEqual(GU_ID, orgs[school.organization_key])
        self.assertEqual("1935", school.end_date)
        self.assertEqual("publish_qualified", school.publication_status)
        self.assertEqual(10, len(self.bundle.claims))
        cards = [a for a in self.bundle.affiliations if a.person_id in {self.pid(r) for r in CARDS}]
        self.assertEqual(8, len(cards))
        self.assertTrue(all(a.organization_key is None and a.pre_oss_temporal_basis=="temporal_relation_uncertain"
                            and a.publication_status=="publish_qualified" for a in cards))
