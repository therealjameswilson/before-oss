import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1279_box540_recheck import ARMY, CASES, OUT, P


class Box540RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts={int(a.key.rsplit("-",1)[1]):a for a in cls.bundle.research_attempts}
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def test_all_seventeen_flagged_dispositions_get_individual_routes(self):
        self.assertEqual(ARMY.keys()|CASES.keys(),self.attempts.keys())
        self.assertEqual(17,len(self.updates))
        for row,a in self.attempts.items():
            u=self.updates[a.person_id]
            self.assertEqual(2,a.attempt_number)
            self.assertIn("Box 540",u.next_action)
            self.assertIsNone(u.personnel_file_reviewed)
            self.assertIsNone(u.name_variants)
        self.assertIn("230/86/37/02",self.attempts[20].next_action)
        self.assertIn("Douglas Gerald",self.attempts[17].rejection_reasons)

    def test_nine_categories_are_not_named_employers(self):
        self.assertEqual(9,len(self.bundle.affiliations))
        self.assertEqual(9,len(self.bundle.claims))
        self.assertEqual([],self.bundle.organizations)
        for row,values in ARMY.items():
            pid=self.attempts[row].person_id
            roles=[a for a in self.bundle.affiliations if a.person_id==pid]
            if values[7] is None:
                self.assertEqual([],roles)
                continue
            a,=roles
            c,=[c for c in self.bundle.claims if c.person_id==pid]
            self.assertEqual(values[8],a.relationship_type)
            self.assertEqual("medium",a.claim_confidence)
            self.assertEqual("publish_qualified",a.publication_status)
            self.assertIsNone(a.organization_name_as_found)
            self.assertIsNone(a.organization_key)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            self.assertIn(P+f"code-{values[5]}",{s.source_key for s in c.sources if s.support_type=="supports"})

    def test_only_two_categories_predate_formal_oss_start(self):
        by_person={a.person_id:r for r,a in self.attempts.items()}
        self.assertEqual({11,26},{by_person[a.person_id] for a in self.bundle.affiliations
                                  if a.pre_oss_temporal_basis=="documented_prewar"})
        self.assertTrue(all("COI" in a.research_notes for a in self.bundle.affiliations
                            if a.pre_oss_temporal_basis=="documented_prewar"))
        for row in (2,6,17):
            self.assertNotIn(self.attempts[row].person_id,{a.person_id for a in self.bundle.claims})
