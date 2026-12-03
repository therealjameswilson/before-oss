from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1297_box561_recheck import CARDS, CASES, EARLY, OUT


class Box561ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people={p.person_id:p for p in cls.bundle.person_updates}

    def test_review_cohort_and_statuses(self):
        self.assertEqual(CARDS.keys() | CASES.keys(),self.attempts.keys())
        self.assertEqual(23,len(self.people))
        self.assertEqual(Counter(requires_archival_review=8,needs_identity_review=8,
                                 occupation_only_found=5,needs_temporal_review=2),
                         Counter(p.research_status for p in self.people.values()))
        self.assertIn("Pvt, not Pfc",self.people[self.attempts[6].person_id].identity_evidence)
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))

    def test_only_two_earlier_army_entries_have_named_affiliation(self):
        army=[a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"]
        self.assertEqual({self.attempts[r].person_id for r in EARLY},{a.person_id for a in army})
        self.assertEqual({"1942-03-23","1942-04-09"},{a.start_date for a in army})
        self.assertTrue(all(a.claim_confidence=="high" and a.organization_key for a in army))
        self.assertTrue(all(a.pre_oss_temporal_basis=="documented_prewar" for a in army))
        for a in self.bundle.affiliations:
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            if a not in army:
                self.assertIn(a.relationship_type,{"unknown","student"})
                self.assertEqual("medium",a.claim_confidence)
                self.assertIsNone(a.organization_key)
        self.assertEqual(9,len(self.bundle.claims))

    def test_namesakes_and_short_fields_do_not_become_claims(self):
        rejected={self.attempts[r].person_id for r in CASES}
        self.assertFalse(rejected & {a.person_id for a in self.bundle.affiliations})
        self.assertIn("different Army name",self.attempts[10].rejection_reasons)
        self.assertIn("Ninomiya",self.attempts[19].rejection_reasons)
        self.assertIn("returned no hit",self.attempts[26].rejection_reasons)
        self.assertTrue(all(any(s.support_type=="supports" for s in cl.sources) for cl in self.bundle.claims))
