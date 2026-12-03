"""Check Box 588 row preservation and durable separation of civilian and military roles."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1324_box588_closeout import CORPORAL, OFFICER, OUT, PASQUALINO, PATCH, PISES


class Box588CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = OUT.read_text(encoding="utf-8")
        cls.bundle = EvidenceBundle.model_validate_json(cls.raw)
        cls.people_by_row = {}
        for attempt in cls.bundle.research_attempts:
            _, p, _, r = attempt.key.split("-")
            cls.people_by_row[int(p[1:])*100+int(r)] = attempt.person_id

    def roles(self, k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people_by_row[k]]

    def test_all_filings_without_the_out_of_sequence_box_587_row(self):
        self.assertEqual({35846,35901}|set(range(35903,35938)), self.people_by_row.keys())
        self.assertEqual(37, len(set(self.people_by_row.values())))

    def test_paterni_keeps_separate_filings_and_civilian_employers(self):
        self.assertNotEqual(self.people_by_row[OFFICER],self.people_by_row[CORPORAL])
        self.assertFalse(self.roles(CORPORAL))
        changes={u.person_id:u for u in self.bundle.person_updates}
        self.assertEqual("confirmed",changes[self.people_by_row[OFFICER]].identity_status)
        self.assertEqual("probable",changes[self.people_by_row[CORPORAL]].identity_status)
        army,secret,va=self.roles(OFFICER)
        self.assertEqual(("military_assignment", "Enlisted U.S. Army soldier", "1943-02","1943-09"),
                         (army.relationship_type,army.role_title,army.start_date,army.end_date))
        self.assertTrue(army.immediate_pre_oss)
        self.assertEqual(("employment", "named",None),(secret.relationship_type,secret.employer_name_status,secret.end_date))
        self.assertTrue(secret.last_civilian_pre_service)
        self.assertFalse(secret.immediate_pre_oss)
        self.assertEqual(("employment","named"),(va.relationship_type,va.employer_name_status))
        self.assertFalse(va.last_civilian_pre_service)

    def test_parallel_paterson_filings_are_not_copied(self):
        self.assertNotEqual(self.people_by_row[35924],self.people_by_row[35925])
        self.assertFalse(self.roles(35924))
        self.assertEqual({"military_assignment","unknown"},{x.relationship_type for x in self.roles(35925)})

    def test_postmaster_candidate_is_not_attributed_and_patch_sequence_remains_open(self):
        self.assertFalse(self.roles(PASQUALINO))
        self.assertFalse(self.roles(35915))
        assignment,=self.roles(PATCH)
        self.assertFalse(assignment.immediate_pre_oss)
        self.assertEqual("temporal_relation_uncertain",assignment.pre_oss_temporal_basis)
        self.assertNotIn("1941-12-01",self.raw)

    def test_association_not_paid_work_and_new_claim_confidence(self):
        alliance,=self.roles(PISES)
        self.assertEqual(("professional_affiliation","Siamese Students’ Alliance of America","high"),
                         (alliance.relationship_type,alliance.organization_name_as_found,alliance.claim_confidence))
        self.assertFalse(alliance.last_civilian_pre_service)
        self.assertEqual(Counter(high=1,medium=25),
                         Counter(x.claim_confidence for x in self.bundle.claims if x.key.startswith("b1324-")))
