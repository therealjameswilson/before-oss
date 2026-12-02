import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1277_box528_recheck import CASES, EXACT, OUT, P


class Box528RecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.attempts={int(a.key.rsplit("-",1)[1]):a for a in cls.bundle.research_attempts}
        cls.updates={u.person_id:u for u in cls.bundle.person_updates}

    def test_every_flagged_row_and_six_additional_cards(self):
        self.assertEqual(CASES.keys()|EXACT.keys(),self.attempts.keys())
        self.assertEqual(18,len(self.updates))
        for row,case in CASES.items():
            att=self.attempts[row]
            person=self.updates[att.person_id]
            self.assertEqual(case.status,person.research_status)
            self.assertEqual(case.identity,person.identity_status)
            self.assertEqual(3 if row<30 else 2,att.attempt_number)
            self.assertIn("Box 528",person.next_action)
            self.assertIsNone(person.personnel_file_reviewed)

    def test_minisini_employer_and_consulting_are_distinct(self):
        person=self.updates[self.attempts[22].person_id]
        self.assertEqual(["Eugenio Minisini"],person.name_variants)
        roles=[r for r in self.bundle.affiliations if r.person_id==person.person_id]
        president,consultant,delegation=roles
        self.assertEqual(("employment","professional_affiliation","government_assignment"),
                         tuple(r.relationship_type for r in roles))
        self.assertEqual((P+"silurificio",P+"silurificio",P+"newport"),
                         tuple(r.organization_key for r in roles))
        self.assertEqual(("1934","1943-05"),(president.start_date,president.end_date))
        self.assertEqual("documented_prewar",president.pre_oss_temporal_basis)
        for r in (consultant,delegation):
            self.assertEqual("temporal_relation_uncertain",r.pre_oss_temporal_basis)
        self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in roles))
        self.assertIsNone(person.commissioned_officer)

    def test_army_codes_are_qualified_and_name_no_employer_or_school(self):
        for row,(_,_,_,_,_,page,_,kind,_) in EXACT.items():
            pid=self.attempts[row].person_id
            res,=[r for r in self.bundle.affiliations if r.person_id==pid]
            claim,=[c for c in self.bundle.claims if c.person_id==pid]
            self.assertEqual(kind,res.relationship_type)
            self.assertEqual("medium",res.claim_confidence)
            self.assertEqual("publish_qualified",res.publication_status)
            self.assertIsNone(res.organization_key)
            self.assertIsNone(res.organization_name_as_found)
            self.assertIn(P+f"code-{page}",{s.source_key for s in claim.sources if s.support_type=="supports"})
        self.assertEqual(9,len(self.bundle.claims))

    def test_namesake_and_padded_leads_publish_no_claims(self):
        excluded={self.attempts[r].person_id for r in (12,17,18,20,21,25,27,31,33,34,35)}
        self.assertTrue(excluded.isdisjoint({c.person_id for c in self.bundle.claims}))
        self.assertIn("different name",self.attempts[25].rejection_reasons)
        self.assertIn("Neither generation",self.attempts[35].rejection_reasons)
