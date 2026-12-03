from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1302_box566_recheck import CARDS, CASES, GLASER_MAY, GLASER_OCT, OAKE, OAKLEY, OUT, PBS


class Box566ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-",1)[-1]): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}
        cls.claims = {c.affiliation_key:c for c in cls.bundle.claims}
        cls.sources = {s.key:s.stable_url for s in cls.bundle.sources}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def support_urls(self,role):
        return {self.sources[s.source_key] for s in self.claims[role.key].sources if s.support_type == "supports"}

    def test_exact_cohort_and_archive_queue(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(11, len(self.people))
        self.assertEqual(Counter(occupation_only_found=3, requires_archival_review=4,
                                 needs_identity_review=3, documented_prewar_employer_found=1),
                         Counter(p.research_status for p in self.people.values()))
        self.assertFalse(self.roles(OAKE), "The documented Brown faculty member is not an independently matched OSS filing.")
        self.assertEqual("probable", self.people[self.attempts[OAKE].person_id].identity_status)
        self.assertEqual(Counter(high=4, medium=6), Counter(c.claim_confidence for c in self.bundle.claims))

    def test_oakley_keeps_roles_distinct_and_last_employer_unset(self):
        person_id = self.attempts[OAKLEY].person_id
        self.assertEqual(["Helen Margaret Oakley", "Helen Oakley Dance"], self.people[person_id].name_variants)
        roles = self.roles(OAKLEY)
        employers = {a.organization_name_as_found:a for a in roles if a.relationship_type == "employment"}
        self.assertEqual({"Master Records Inc.", "Joe Glaser’s office"}, set(employers))
        self.assertIn(PBS, self.support_urls(employers["Master Records Inc."]))
        self.assertEqual({GLASER_MAY, GLASER_OCT}, self.support_urls(employers["Joe Glaser’s office"]))
        self.assertIn("1939", self.claims[employers["Joe Glaser’s office"].key].temporal_assessment)
        publication, = [a for a in roles if a.organization_name_as_found == "Down Beat"]
        self.assertEqual("professional_affiliation", publication.relationship_type)
        immediate, = [a for a in roles if a.immediate_pre_oss]
        self.assertEqual(("military_assignment", "probable_immediate", "medium", "publish_qualified"),
                         (immediate.relationship_type, immediate.pre_oss_temporal_basis,
                          immediate.claim_confidence, immediate.publication_status))
        self.assertTrue(all(not a.last_civilian_pre_service for a in roles))

    def test_coded_civilian_roles_and_reserve_entry(self):
        for row,starts in ((20,"Manager"),(21,"Chauffeur"),(27,"Salesperson")):
            role, = self.roles(row)
            self.assertTrue(role.role_title.startswith(starts))
            self.assertEqual(("unknown", "temporal_relation_uncertain", None),
                             (role.relationship_type, role.pre_oss_temporal_basis, role.organization_key))
        self.assertIn("not evidence of the date of active-duty induction", self.roles(27)[0].research_notes)
        self.assertEqual(["William J Oates Jr."], self.people[self.attempts[21].person_id].name_variants)
        self.assertFalse(self.roles(22))
