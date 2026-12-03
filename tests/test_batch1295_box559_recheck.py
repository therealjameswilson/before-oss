from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1295_box559_recheck import (
    CARDS, CASES, ELIZABETH, ESTELLE, NWLB_ID, OEM, OSGOOD, OUT, OWI, PAUL, RICHARD,
)


class Box559ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {
            (int(a.key.split("-")[1][1:]), int(a.key.rsplit("-",1)[-1])): a
            for a in cls.bundle.research_attempts
        }
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def pid(self,key):
        return self.attempts[key].person_id

    def test_dispositions_and_printed_notes(self):
        self.assertEqual(CARDS.keys() | CASES.keys() | {OSGOOD}, self.attempts.keys())
        self.assertEqual(Counter(requires_archival_review=5,needs_identity_review=6,
                                 needs_temporal_review=1,occupation_only_found=2,completed=1),
                         Counter(p.research_status for p in self.people.values()))
        self.assertEqual(4,self.attempts[OSGOOD].attempt_number)
        self.assertTrue(all(a.attempt_number==3 for k,a in self.attempts.items() if k!=OSGOOD))
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))
        self.assertIn("Nichnowiitz",self.people[self.pid(ESTELLE)].identity_evidence)
        self.assertIn("also AS",self.people[self.pid(ELIZABETH)].identity_evidence)

    def test_nicholas_enlistment_is_not_employment_or_a_direct_transfer(self):
        high, = [a for a in self.bundle.affiliations if a.claim_confidence=="high"]
        self.assertEqual(self.pid(RICHARD),high.person_id)
        self.assertEqual("1941-01-15",high.start_date)
        self.assertEqual("military_assignment",high.relationship_type)
        self.assertEqual("documented_prewar",high.pre_oss_temporal_basis)
        self.assertFalse(high.immediate_pre_oss)
        self.assertFalse(high.last_civilian_pre_service)
        cats=[a for a in self.bundle.affiliations if a.relationship_type=="unknown"]
        self.assertEqual(3,len(cats))
        self.assertTrue(all(a.organization_key is None and a.claim_confidence=="medium" for a in cats))
        self.assertIn("Anthony, not B",self.attempts[PAUL].rejection_reasons)
        self.assertIn("Rosenblatt",self.attempts[RICHARD].rejection_reasons)

    def test_1942_government_assignment_is_qualified_and_keeps_1943_title_separate(self):
        role, = [a for a in self.bundle.affiliations if a.person_id==self.pid(OSGOOD)]
        self.assertEqual("government_assignment",role.relationship_type)
        self.assertEqual("probable",role.identity_confidence)
        self.assertEqual("medium",role.claim_confidence)
        self.assertEqual("publish_qualified",role.publication_status)
        self.assertEqual("Public-information contact on labor disputes",role.role_title)
        self.assertIn("May 1942",role.date_precision)
        self.assertIsNone(role.start_date)
        self.assertFalse(role.immediate_pre_oss)
        orgs={o.key:o for o in self.bundle.organizations}
        self.assertEqual(NWLB_ID,orgs[role.organization_key].organization_id)
        claim, = [c for c in self.bundle.claims if c.affiliation_key==role.key]
        urls={s.key:s.stable_url for s in self.bundle.sources}
        self.assertEqual({OEM},{urls[s.source_key] for s in claim.sources if s.support_type=="supports"})
        self.assertIn(OWI,{urls[s.source_key] for s in claim.sources if s.support_type=="context_only"})
