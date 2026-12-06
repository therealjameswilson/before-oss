"""Guard against treating a catalog observation as a hire or transfer date."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1429_box693_closeout import OUT, ROWS, roles


class Batch1429Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_box_boundary_and_distinct_robert_scott_filings(self):
        self.assertEqual(set(ROWS),{(417,46),(418,1),(418,2),(418,3),(418,4)})
        self.assertEqual(len({x.person_id for x in self.bundle.research_attempts}),5)
        self.assertEqual((ROWS[417,46][2],ROWS[418,1][2]),("","empty"))
        self.assertTrue(all(not roles(pos) for pos in ((417,46),(418,1),(418,4))))

    def test_revise_alabama_job_and_fbi_start_in_place(self):
        faculty,=(a for a in self.bundle.affiliations if a.key=="winston-scott-alabama-b856")
        fbi,=(a for a in self.bundle.affiliations if a.key=="winston-scott-fbi-b856")
        self.assertEqual(faculty.role_title,"Assistant in Commercial Mathematics")
        self.assertEqual(faculty.pre_oss_temporal_basis,"documented_prewar")
        self.assertEqual(faculty.employer_name_status,"named")
        self.assertFalse(faculty.last_civilian_pre_service)
        self.assertIsNone(faculty.start_date)
        self.assertIsNone(faculty.end_date)
        self.assertEqual((fbi.start_date,fbi.end_date,fbi.relationship_type,fbi.immediate_pre_oss),
                         ("1941-03-17",None,"government_assignment",True))
        former,=(c for c in self.bundle.claims if c.key=="winston-scott-alabama-last-civilian-b856")
        self.assertEqual(former.claim_type,"other_pre_oss_affiliation")
        self.assertEqual(len([s for s in former.sources if "alabama-" in s.source_key]),2)

    def test_university_degrees_are_not_payroll_and_scotto_remains_a_candidate(self):
        self.assertTrue(all(a["kind"]=="student" for a in roles((418,2))))
        scotto,=(a for a in self.bundle.affiliations if a.key=="b1429-box693-p418-3-1")
        self.assertEqual((scotto.relationship_type,scotto.identity_confidence,scotto.claim_confidence,
                          scotto.publication_status),("professional_affiliation","probable","medium","publish_qualified"))
        self.assertIsNone(scotto.organization_key)
        self.assertIsNone(scotto.employer_name_status)
        self.assertFalse(scotto.immediate_pre_oss or scotto.last_civilian_pre_service)
