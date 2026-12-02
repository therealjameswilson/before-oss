import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1276_box527_recheck import CASES, OUT


class Box527RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts={(int(a.key.split("-")[1][1:]),int(a.key.rsplit("-",1)[1])):a
                      for a in cls.bundle.research_attempts}
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def test_exact_two_page_selection_and_statuses(self):
        self.assertEqual(CASES.keys(),self.attempts.keys())
        self.assertEqual(19,len(self.updates))
        for (page,row),a in self.attempts.items():
            u=self.updates[a.person_id]
            self.assertEqual(4 if page==322 else 3,a.attempt_number)
            self.assertEqual(CASES[page,row].status,u.research_status)
            self.assertEqual(CASES[page,row].identity,u.identity_status)
            self.assertIn("Box 527",u.next_action)
            self.assertIsNone(u.personnel_file_reviewed)
            self.assertIsNone(u.name_variants)

    def test_milliken_roles_keep_school_and_wartime_employment_separate(self):
        pid=self.attempts[322,39].person_id
        school,navy=[r for r in self.bundle.affiliations if r.person_id==pid]
        self.assertEqual(("student","high","documented_prewar"),(
            school.relationship_type,school.claim_confidence,school.pre_oss_temporal_basis))
        self.assertEqual(("1937","1938"),(school.start_date,school.end_date))
        self.assertEqual(("employment","medium","temporal_relation_uncertain","publish_qualified"),(
            navy.relationship_type,navy.claim_confidence,navy.pre_oss_temporal_basis,navy.publication_status))
        self.assertIsNone(navy.start_date)
        self.assertIsNone(navy.end_date)
        for aff in (school,navy):
            self.assertFalse(aff.immediate_pre_oss)
            self.assertFalse(aff.last_civilian_pre_service)
        self.assertEqual(
            {"242079a5-4289-5105-83e6-51898d6cb032","334ff8d4-129b-5458-a3d8-555bc13dd296"},
            {o.organization_id for o in self.bundle.organizations},
        )

    def test_only_exact_wartime_cards_supply_qualified_categories(self):
        for locator,kind,support_key in (((322,42),"unknown","b1276-p322-sales"),((323,1),"student","b1276-p323-student")):
            pid=self.attempts[locator].person_id
            affiliation,=[v for v in self.bundle.affiliations if v.person_id==pid]
            claim,=[v for v in self.bundle.claims if v.person_id==pid]
            self.assertEqual(kind,affiliation.relationship_type)
            self.assertEqual("medium",affiliation.claim_confidence)
            self.assertEqual("temporal_relation_uncertain",affiliation.pre_oss_temporal_basis)
            self.assertIsNone(affiliation.organization_name_as_found)
            self.assertIsNone(affiliation.organization_key)
            self.assertIn(support_key,{s.source_key for s in claim.sources if s.support_type=="supports"})
        self.assertEqual(4,len(self.bundle.claims))
        self.assertNotIn(self.attempts[322,38].person_id,{c.person_id for c in self.bundle.claims})
        self.assertNotIn(self.attempts[322,40].person_id,{c.person_id for c in self.bundle.claims})
