from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1296_box560_recheck import (
    BOARD, CARDS, CASES, HARRY, INITIALS, NICK, OUT, PETER, UNION, WARREN,
)


class Box560ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={
            (int(a.key.split("-")[1][1:]),int(a.key.rsplit("-",1)[-1])):a
            for a in cls.bundle.research_attempts
        }
        cls.people={p.person_id:p for p in cls.bundle.person_updates}

    def pid(self,key):
        return self.attempts[key].person_id

    def test_statuses_printed_variants_and_archival_locations(self):
        self.assertEqual(CARDS.keys() | CASES.keys(),self.attempts.keys())
        self.assertEqual(Counter(requires_archival_review=11,needs_identity_review=3,
                                 occupation_only_found=3,needs_temporal_review=1),
                         Counter(p.research_status for p in self.people.values()))
        self.assertEqual("critical",self.people[self.pid(INITIALS)].archival_review_priority)
        self.assertIn("230/86/37/04",self.people[self.pid(NICK)].next_action)
        self.assertEqual("confirmed",self.people[self.pid(HARRY)].identity_status)
        self.assertFalse(any(a.person_id in {self.pid(WARREN),self.pid(HARRY)} for a in self.bundle.affiliations))
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))

    def test_peters_matched_interview_supports_two_distinct_earlier_activities(self):
        p=self.people[self.pid(PETER)]
        self.assertEqual("confirmed",p.identity_status)
        self.assertIn("fifth grade",p.identity_evidence)
        self.assertIn("T-4",p.identity_evidence)
        roles={a.role_title:a for a in self.bundle.affiliations if a.person_id==p.person_id}
        self.assertEqual({"Radio work at Fort Monmouth","Violinist and orchestra leader","Musicians’ union affiliation"},roles.keys())
        signal=roles["Radio work at Fort Monmouth"]
        violin=roles["Violinist and orchestra leader"]
        self.assertIn("September 1943",signal.date_precision)
        self.assertEqual("military_assignment",signal.relationship_type)
        self.assertEqual("professional_affiliation",violin.relationship_type)
        self.assertIsNone(violin.organization_key)
        self.assertTrue(all(a.claim_confidence=="confirmed" for a in (signal,violin)))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in roles.values()))

    def test_union_and_other_cards_are_not_employers(self):
        sources={s.key:s.stable_url for s in self.bundle.sources}
        claim_by_affiliation={c.affiliation_key:c for c in self.bundle.claims}
        for a in self.bundle.affiliations:
            self.assertNotIn(a.relationship_type,{"employment","self_employment"})
            if a.person_id==self.pid(PETER):
                claim=claim_by_affiliation[a.key]
                supports={sources[l.source_key] for l in claim.sources if l.support_type=="supports"}
                self.assertEqual({UNION if a.claim_confidence=="high" else BOARD},supports)
            else:
                self.assertIsNone(a.organization_key)
                self.assertEqual("medium",a.claim_confidence)
                self.assertEqual("temporal_relation_uncertain",a.pre_oss_temporal_basis)
        self.assertEqual(6,len(self.bundle.claims))
