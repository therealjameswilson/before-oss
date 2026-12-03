"""Box 573 safeguards for an evidence upgrade and protected identities."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1309_box573_recheck import (
    BARD, CARLA, CASES, DONN, HARRY, JOHNE, JOHNP, JOSEPH, JWT_AFFILIATION,
    JWT_CLAIM, LOIS, OLD, OUT, P, RADIO, ROBERT, WALTER,
)


class Box573ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-", 1)[-1]): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}
        cls.sources = {s.key: s for s in cls.bundle.sources}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def test_complete_review_cohort_excludes_only_previously_reviewed_officer(self):
        self.assertEqual(set(range(7, 27)), self.attempts.keys() | {JOSEPH})
        self.assertNotIn(JOSEPH, self.attempts)
        self.assertEqual(19, len(self.people))
        self.assertEqual(5, sum(case[2] == OLD for case in CASES.values()))

    def test_explicit_immediate_claim_reuses_prior_keys(self):
        prior_path = OUT.parent / "evidence-page350-omeara-oneill-review_batch-720_2026-10-04.json"
        prior = EvidenceBundle.model_validate_json(prior_path.read_text(encoding="utf-8"))
        old = next(af for af in prior.affiliations if af.key == JWT_AFFILIATION)
        current, chicago, press = self.roles(WALTER)
        self.assertEqual("probable_immediate", old.pre_oss_temporal_basis)
        self.assertEqual((old.key, old.person_id), (current.key, current.person_id))
        self.assertEqual(("explicit_immediate", "high", "published"),
                         (current.pre_oss_temporal_basis, current.claim_confidence, current.publication_status))
        self.assertTrue(current.immediate_pre_oss)
        self.assertFalse(current.last_civilian_pre_service)
        self.assertIsNone(current.end_date)
        self.assertEqual(chicago.organization_key, current.organization_key)
        self.assertEqual(("Chicago", "1932", False), (chicago.city, chicago.end_date, chicago.immediate_pre_oss))
        self.assertEqual(("Fond du Lac Commonwealth", "medium", False),
                         (press.organization_name_as_found, press.claim_confidence, press.immediate_pre_oss))
        claim, = [c for c in self.bundle.claims if c.affiliation_key == current.key]
        self.assertEqual(JWT_CLAIM, claim.key)
        supporting = [s.source_key for s in claim.sources if s.support_type == "supports"]
        self.assertIn(RADIO, [self.sources[k].stable_url for k in supporting])
        self.assertNotIn(P+"broadcast", supporting)  # Later OPA appointment is context.

    def test_army_entry_and_civilian_category_are_not_employers(self):
        for row, day, category, label in (
            (JOHNP, "1944-01-03", "student", "Student"),
            (ROBERT, "1944-01-18", "student", "Student"),
            (HARRY, "1942-05-05", "unknown", "Accountants and auditors"),
            (19, "1943-03-11", "unknown", "Bookkeepers and cashiers, except bank cashiers"),
            (21, "1943-05-10", "unknown", "Sales clerks"),
        ):
            entry, civilian = self.roles(row)
            self.assertEqual(("military_assignment", day), (entry.relationship_type, entry.start_date))
            self.assertEqual("documented_prewar" if row == HARRY else "temporal_relation_uncertain", entry.pre_oss_temporal_basis)
            self.assertFalse(entry.immediate_pre_oss or civilian.last_civilian_pre_service)
            self.assertEqual(category, civilian.relationship_type)
            self.assertTrue(civilian.role_title.startswith(label))
            self.assertIsNone(civilian.organization_key)
        self.assertEqual(Counter(high=3, medium=10), Counter(c.claim_confidence for c in self.bundle.claims))

    def test_no_borrowed_claim_for_conflicting_identifier_or_unresolved_alias(self):
        self.assertIn("aka Regi", self.attempts[LOIS].rejection_reasons)
        self.assertIn("Box 572", self.attempts[JOHNE].rejection_reasons)
        self.assertEqual(BARD, self.sources[P+"bard"].stable_url)
        for row in (JOHNE, CARLA, DONN):
            self.assertFalse(self.roles(row))
            self.assertEqual("conflicting_sources", self.people[self.attempts[row].person_id].research_status)
