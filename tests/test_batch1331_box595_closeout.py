"""Box 595 regression checks for oil employment, entry dates and name conflicts."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1331_box595_closeout import (
    CASES, OUT, PENROSE, PEPPER, PERATINO, PERICA, PERICHA,
)


class Box595CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[k]]

    def test_every_filing_is_reviewed_separately(self):
        self.assertEqual(CASES.keys(),self.people.keys())
        self.assertEqual(29,len(set(self.people.values())))
        self.assertEqual(Counter(requires_archival_review=8,needs_temporal_review=10,needs_identity_review=7,
                                 verified_employer_found=1,documented_prewar_employer_found=1,
                                 occupation_only_found=1,conflicting_sources=1),
                         Counter(u.research_status for u in self.bundle.person_updates))

    def test_perica_keeps_verified_oil_employment_without_inferred_end_or_assignment_to_pericha(self):
        army,code,job=self.roles(PERICA)
        self.assertEqual(("Standard Oil Barge Line","employment","high",None,False,False),
                         (job.organization_name_as_found,job.relationship_type,job.claim_confidence,job.end_date,
                          job.last_civilian_pre_service,job.immediate_pre_oss))
        self.assertIsNone(army.start_date)
        self.assertIn("glass",code.role_title)
        self.assertIsNone(code.organization_key)
        self.assertFalse(self.roles(PERICHA))
        conflicts=[c.claim_text for c in self.bundle.claims if c.person_id==self.people[PERICA]
                   and c.publication_status=="conflicting"]
        self.assertEqual(2,len(conflicts))
        self.assertTrue(any("1941" in c for c in conflicts))
        self.assertTrue(any("November 4, 1942" in c for c in conflicts))

    def test_peratino_cpl_army_entry_and_oss_start_are_separate(self):
        army,=self.roles(PERATINO)
        self.assertEqual(("military_assignment","1943-05-15","1943-08-09",True,False),
                         (army.relationship_type,army.start_date,army.end_date,army.immediate_pre_oss,
                          army.last_civilian_pre_service))
        self.assertFalse(self.roles(22))

    def test_pepper_training_is_not_civilian_employment(self):
        army,greeley,ritchie=self.roles(PEPPER)
        self.assertEqual("1942-12-07",army.start_date)
        self.assertEqual(("Greeley","Cascade"),(greeley.city,ritchie.city))
        self.assertTrue(all(a.relationship_type=="military_assignment" and not a.immediate_pre_oss
                            for a in (army,greeley,ritchie)))

    def test_penrose_association_retained_and_may_entry_not_a_formal_oss_start(self):
        dean,neca=self.roles(PENROSE)
        self.assertEqual("Assistant Dean of Men",dean.role_title)
        self.assertEqual(("Near East College Association",None,True,False),
                         (neca.organization_name_as_found,neca.end_date,neca.last_civilian_pre_service,
                          neca.immediate_pre_oss))
        self.assertIn("before the OSS was formally established",neca.research_notes)

    def test_late_cards_and_unresolved_name_candidates_remain_unpublished(self):
        self.assertFalse(any(self.roles(k) for k in (11,13,17,19,27,28,31)))
        self.assertEqual(Counter(confirmed=1,high=4,medium=21,conflicting=2),Counter(
            c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1331-")))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
