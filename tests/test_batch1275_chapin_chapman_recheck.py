import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1275_chapin_chapman_recheck import CASES, OUT, P, Q


class ChapinChapmanRecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def test_all_page_77_candidates_have_an_individual_follow_up(self):
        entries={int(a.key.rsplit("-",1)[1]):a for a in self.bundle.research_attempts if a.key.startswith(P)}
        self.assertEqual(CASES.keys(),entries.keys())
        self.assertEqual(11,len(self.bundle.research_attempts))
        self.assertEqual(11,len(self.updates))
        for row,entry in entries.items():
            u=self.updates[entry.person_id]
            self.assertEqual(2,entry.attempt_number)
            self.assertEqual(CASES[row][3],u.research_status)
            self.assertIn(f"Box {CASES[row][1]}",u.next_action)
            self.assertIsNone(u.personnel_file_reviewed)
            self.assertIsNone(u.name_variants)
            self.assertNotIn(u.person_id,{c.person_id for c in self.bundle.claims})
        self.assertIn("both indexed jackets",entries[2].next_action)
        self.assertIn("WN 14241",entries[2].next_action)

    def test_two_cited_employers_not_an_immediate_transfer(self):
        self.assertEqual(2,len(self.bundle.claims))
        self.assertEqual(2,len(self.bundle.affiliations))
        newer,earlier=self.bundle.affiliations
        self.assertEqual("General Foods Corp.",newer.organization_name_as_found)
        self.assertTrue(newer.last_civilian_pre_service)
        self.assertEqual("1929",newer.start_date)
        self.assertIsNone(newer.end_date)
        self.assertEqual("Silver, Burdett & Co.",earlier.organization_name_as_found)
        self.assertFalse(earlier.last_civilian_pre_service)
        self.assertIsNone(earlier.start_date)
        self.assertIsNone(earlier.end_date)
        for item in (newer,earlier):
            self.assertEqual("employment",item.relationship_type)
            self.assertEqual("high",item.claim_confidence)
            self.assertEqual("documented_prewar",item.pre_oss_temporal_basis)
            self.assertFalse(item.immediate_pre_oss)
        self.assertEqual({"last_civilian_pre_service","other_pre_oss_affiliation"},
                         {c.claim_type for c in self.bundle.claims})
        for claim in self.bundle.claims:
            self.assertIn(Q+"obit",{s.source_key for s in claim.sources if s.support_type=="supports"})

    def test_identity_and_commission_tied_to_wartime_citation(self):
        attempt,=[a for a in self.bundle.research_attempts if a.key.startswith(Q)]
        identity=self.updates[attempt.person_id]
        self.assertEqual(3,attempt.attempt_number)
        self.assertEqual("high_confidence",identity.identity_status)
        self.assertEqual("commissioned_army_officer",identity.personnel_category)
        self.assertIs(identity.commissioned_officer,True)
        self.assertIn("Howard Mulford Chapin",identity.name_variants)
        self.assertIn("Howard Millar Chapin",identity.identity_evidence)
        self.assertIsNone(identity.personnel_file_reviewed)
