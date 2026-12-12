"""Regressions for Box 832's separate identities and distinct affiliation types."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1569_box832_closeout import OUT, P, PRIOR_ATTEMPTS, ROWS


class Box832EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.affs={a.key:a for a in cls.bundle.affiliations}
        cls.claims={c.key:c for c in cls.bundle.claims}
        cls.attempts={a.key.removeprefix(P):a for a in cls.bundle.research_attempts}

    def test_every_filing_gets_one_new_attempt_at_the_correct_ordinal(self):
        self.assertEqual(set(self.attempts), {f"p{p}-attempt-{r}" for p,r in ROWS})
        self.assertEqual(len(self.bundle.person_updates),26)
        for (page,row),prior in PRIOR_ATTEMPTS.items():
            a=self.attempts[f"p{page}-attempt-{row}"]
            self.assertEqual(a.attempt_number,prior+1)
            self.assertTrue(a.next_action)

    def test_coi_is_the_assignment_and_fbn_is_the_last_civilian_employer(self):
        coi=self.affs[P+"p500-43-1"]
        fbn=self.affs["george-white-federal-bureau-of-narcotics"]
        self.assertEqual((coi.relationship_type,coi.start_date),("military_assignment","1942-05"))
        self.assertTrue(coi.immediate_pre_oss)
        self.assertFalse(coi.last_civilian_pre_service)
        self.assertEqual((fbn.relationship_type,fbn.employer_name_status),("employment","named"))
        self.assertTrue(fbn.last_civilian_pre_service)
        self.assertFalse(fbn.immediate_pre_oss)
        self.assertIsNone(fbn.start_date)
        self.assertEqual(self.claims["immediate-george-white-federal-bureau-of-narcotics"].affiliation_key,coi.key)

    def test_named_press_and_unnamed_detective_agency_have_different_evidence(self):
        private=self.affs["george-white-private-investigator-b1010"]
        self.assertEqual((private.relationship_type,private.employer_name_status),("employment","unnamed"))
        self.assertIsNone(private.organization_name_as_found)
        for n in range(2,6):
            press=self.affs[P+f"p500-43-{n}"]
            self.assertEqual((press.claim_confidence,press.employer_name_status),("medium","named"))
            self.assertIsNone(press.start_date)
            self.assertIsNone(press.end_date)
        for key in ("appointments","press-college"):
            c=self.claims[P+"george-conflict-"+key]
            self.assertEqual(c.publication_status,"conflicting")
            self.assertIn("contradicts",{s.support_type for s in c.sources})

    def test_job_categories_do_not_leak_between_john_white_filings(self):
        a,b=(self.affs[f"john-a-white-army-occupation-row{i}-b1011"] for i in (6,7))
        self.assertNotEqual(a.person_id,b.person_id)
        self.assertEqual((a.occupation,b.occupation),("actor","boarding-house or lodging-house keeper"))
        for aff in (a,b,self.affs["james-white-army-occupation-row5-b1011"]):
            self.assertIsNone(aff.end_date)
            self.assertEqual(aff.relationship_type,"unknown")
        for row in (2,10):
            self.assertNotIn(self.attempts[f"p501-attempt-{row}"].person_id,{x.person_id for x in self.affs.values()})


if __name__=="__main__":
    unittest.main()
