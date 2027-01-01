import json
from pathlib import Path
import re
import unittest

from oss_research.evidence import EvidenceBundle


class Box852EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "research/evidence-box852-closeout_batch-1591_2026-12-12.json"
        if not path.exists():
            raise unittest.SkipTest("Local evidence bundle not installed: " + path.name)
        cls.bundle = EvidenceBundle.model_validate(json.loads(path.read_text(encoding="utf-8")))
        cls.cases = {}
        for attempt, person in zip(cls.bundle.research_attempts,cls.bundle.person_updates,strict=True):
            row = int(re.search(r"page 513 row (\d+);",attempt.query_text).group(1))
            cls.cases[row] = person
        cls.roles = {a.key:a for a in cls.bundle.affiliations}
        cls.claims = {c.key:c for c in cls.bundle.claims}

    def test_full_cohort_and_separate_woolington_filings(self):
        self.assertEqual(set(self.cases),set(range(9,41)))
        self.assertEqual(len({v.person_id for v in self.cases.values()}),32)
        self.assertEqual(self.cases[37].identity_status,"ambiguous")
        self.assertEqual(self.cases[38].identity_status,"confirmed")

    def test_woodhouse_roles_do_not_imply_employment(self):
        roles = [r for r in self.roles.values() if r.person_id==self.cases[11].person_id]
        self.assertEqual({r.relationship_type for r in roles},{"student","military_assignment"})
        self.assertTrue(all(not (r.immediate_pre_oss or r.last_civilian_pre_service) for r in roles))
        self.assertEqual(self.cases[11].research_status,"needs_temporal_review")

    def test_woolley_host_assignment_distinct_from_parent_service(self):
        coi = self.roles["b1591-box852-39-1"]
        self.assertEqual(coi.relationship_type,"government_assignment")
        self.assertEqual(coi.pre_oss_temporal_basis,"probable_immediate")
        self.assertEqual(coi.publication_status,"publish_qualified")
        self.assertFalse(self.roles["woolley-royal-navy-b1023"].immediate_pre_oss)
        ids = self.claims["identity-hga-woolley-b1023"].sources
        self.assertIn(("b1591-box852-woolley-cia","contradicts"),{(s.source_key,s.support_type) for s in ids})

    def test_woodland_name_conflict_withdraws_occupation(self):
        self.assertEqual(self.cases[13].identity_status,"conflicting")
        role = self.roles["louis-k-woodland-army-occupation-b1023"]
        self.assertIsNone(role.occupation)
        self.assertEqual(role.publication_status,"conflicting")
        self.assertIsNone(self.cases[13].personnel_file_reviewed)

    def test_distinctive_candidates_remain_qualified(self):
        for n,k in ((34,"woolbert-foreign-affairs-b1023"),(35,"iris-woolcock-photographer-b1023")):
            self.assertEqual(self.cases[n].identity_status,"probable")
            self.assertEqual(self.roles[k].publication_status,"publish_qualified")
        self.assertTrue(self.cases[34].replace_name_variants)
        self.assertNotIn("Robert Gale Woolbert", self.cases[34].name_variants)

    def test_woodring_is_an_identity_citation_not_a_pre_oss_role(self):
        claim = self.claims["b1591-box852-woodring-identity"]
        self.assertEqual(claim.claim_type,"identity")
        self.assertIsNone(claim.affiliation_key)
        self.assertFalse(any(role.person_id==claim.person_id for role in self.roles.values()))
        self.assertEqual(self.cases[16].research_status,"requires_archival_review")
