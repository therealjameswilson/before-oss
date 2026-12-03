from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1299_box563_recheck import BOXWOOD, CARDS, CASES, NORDBLOM, NORRELL, OUT


class Box563ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={(int(a.key.split("-")[1][1:]),int(a.key.rsplit("-",1)[-1])):a
                      for a in cls.bundle.research_attempts}
        cls.people={p.person_id:p for p in cls.bundle.person_updates}

    def pid(self,key):
        return self.attempts[key].person_id

    def test_exact_cohort_and_review_dispositions(self):
        self.assertEqual(CARDS.keys() | CASES.keys(),self.attempts.keys())
        self.assertEqual(16,len(self.people))
        self.assertEqual(Counter(requires_archival_review=2,needs_identity_review=8,
                                 occupation_only_found=4,needs_temporal_review=2),
                         Counter(p.research_status for p in self.people.values()))
        self.assertEqual("critical",self.people[self.pid((344,45))].archival_review_priority)
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))

    def test_civilian_categories_do_not_become_employers(self):
        roles={a.person_id:a for a in self.bundle.affiliations if a.relationship_type!="military_assignment"}
        self.assertEqual({self.pid(k) for k in CARDS},roles.keys())
        self.assertTrue(all(not a.organization_key and a.relationship_type in {"student","unknown"} for a in roles.values()))
        self.assertIn("Farm manager",roles[self.pid(NORDBLOM)].role_title)
        self.assertIn("Carpenter",roles[self.pid(NORRELL)].role_title)
        army={a.person_id:a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"}
        self.assertEqual({self.pid(NORDBLOM),self.pid(NORRELL)},army.keys())
        self.assertEqual({"1943-01-06","1945-03-14"},{a.start_date for a in army.values()})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service and
                            a.pre_oss_temporal_basis=="temporal_relation_uncertain" for a in self.bundle.affiliations))
        self.assertEqual(Counter(medium=8),Counter(c.claim_confidence for c in self.bundle.claims))

    def test_naval_candidate_and_other_namesakes_are_not_claims(self):
        self.assertTrue(any(s.stable_url==BOXWOOD for s in self.bundle.sources))
        self.assertIn("Boxwood",self.attempts[344,37].rejection_reasons)
        case_ids={self.pid(k) for k in CASES}
        self.assertFalse(case_ids & {a.person_id for a in self.bundle.affiliations})
        self.assertFalse(case_ids & {c.person_id for c in self.bundle.claims})
