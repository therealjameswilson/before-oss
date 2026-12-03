from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1304_box568_recheck import (
    ADJUTANT, CARDS, CASES, INITIALS, JUSTIN, MYRL, OBITUARY, ODA, ODDO, ODELL, OUT, RAYMOND,
)


class Box568ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-",1)[-1]): a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}
        cls.sources = {s.key:s.stable_url for s in cls.bundle.sources}
        cls.claims = {r.affiliation_key:r for r in cls.bundle.claims}

    def roles(self,r):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[r].person_id]

    def test_covers_25_dispositions_and_keeps_unproved_cases_distinct(self):
        self.assertEqual(CASES.keys() | CARDS.keys(), self.attempts.keys())
        self.assertEqual(25, len(self.people))
        self.assertEqual({3}, {v.attempt_number for v in self.attempts.values()})
        self.assertNotEqual(self.attempts[INITIALS].person_id, self.attempts[29].person_id)
        self.assertIn("excluded", self.attempts[INITIALS].research_notes)
        for r in (RAYMOND, ODA, ODDO, ODELL, INITIALS, 29):
            self.assertFalse(self.roles(r))
        self.assertIn("993", self.attempts[ODDO].rejection_reasons)
        self.assertIn("after OSS", self.attempts[ODELL].rejection_reasons)
        self.assertEqual(Counter(high=2, medium=7), Counter(c.claim_confidence for c in self.bundle.claims))

    def test_cic_is_qualified_and_never_civilian_employment(self):
        roles = self.roles(JUSTIN)
        self.assertEqual(4, len(roles))
        cic, = [r for r in roles if r.immediate_pre_oss]
        self.assertEqual(("Counter-Intelligence Corps","military_assignment","probable_immediate","medium","Panama"),
                         (cic.organization_name_as_found,cic.relationship_type,cic.pre_oss_temporal_basis,cic.claim_confidence,cic.country))
        links = {self.sources[s.source_key] for s in self.claims[cic.key].sources if s.support_type=="supports"}
        self.assertEqual({OBITUARY},links)
        self.assertEqual(2,len([r for r in roles if r.relationship_type=="student"]))
        self.assertTrue(all(not r.last_civilian_pre_service for r in roles))
        self.assertTrue(self.people[cic.person_id].commissioned_officer)

    def test_original_auxiliary_name_is_not_later_wac_and_code_names_no_employer(self):
        roles = self.roles(MYRL)
        auxiliary, = [r for r in roles if r.relationship_type=="government_assignment"]
        self.assertEqual(("Women's Army Auxiliary Corps","1943-03-31","temporal_relation_uncertain"),
                         (auxiliary.organization_name_as_found,auxiliary.start_date,auxiliary.pre_oss_temporal_basis))
        self.assertFalse(auxiliary.immediate_pre_oss)
        context = {self.sources[s.source_key] for s in self.claims[auxiliary.key].sources if s.support_type=="context_only"}
        self.assertIn(ADJUTANT,context)
        civilian, = [r for r in roles if r.relationship_type=="unknown"]
        self.assertIsNone(civilian.organization_key)
        self.assertTrue(civilian.role_title.startswith("General clerk"))
