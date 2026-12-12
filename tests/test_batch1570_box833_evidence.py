"""Guard Box 833's dated observations, rejected leads, and printed variants."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1570_box833_closeout import OUT, P, ROWS


class Box833EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={a.key.removeprefix(P):a for a in cls.bundle.research_attempts}
        cls.affs={a.key:a for a in cls.bundle.affiliations}
        cls.claims={c.key:c for c in cls.bundle.claims}

    def test_every_filing_receives_a_review_at_its_existing_attempt_ordinal(self):
        self.assertEqual(set(self.attempts),{f"p{p}-attempt-{r}" for p,r in ROWS})
        self.assertEqual(len(self.bundle.person_updates),32)
        self.assertEqual(sorted(a.attempt_number for a in self.attempts.values()),[2]*4+[4]*27+[5])

    def test_name_only_leads_are_cited_but_withheld(self):
        for slug,row in (("peregrine",22),("whiteing",40)):
            c=self.claims[P+"candidate-"+slug]
            self.assertEqual(c.person_id,self.attempts[f"p501-attempt-{row}"].person_id)
            self.assertEqual((c.claim_confidence,c.publication_status),("low","withheld_low_confidence"))
            self.assertIsNone(c.affiliation_key)
            self.assertTrue(c.sources)

    def test_student_and_production_events_do_not_date_departure_or_establish_pay(self):
        for key,kind in (("jordan-whitelaw-phillips-student-b1011","student"),
                         ("jordan-whitelaw-lowell-musical-b1011","professional_affiliation")):
            aff=self.affs[key]
            self.assertEqual(aff.relationship_type,kind)
            self.assertIsNone(aff.end_date)
            self.assertFalse(aff.immediate_pre_oss)
            self.assertFalse(aff.last_civilian_pre_service)

    def test_reserve_observations_and_post_oss_cards_do_not_become_employment(self):
        for key in ("norman-white-army-occupation-row19-b1011","wilbur-c-white-army-occupation-row34-b1011"):
            aff=self.affs[key]
            self.assertEqual(aff.pre_oss_temporal_basis,"temporal_relation_uncertain")
            self.assertIsNone(aff.end_date)
            self.assertIsNone(aff.organization_key)
        ids={self.attempts[key].person_id for key in ("p501-attempt-37","p502-attempt-2","p502-attempt-3")}
        self.assertEqual(len(ids),3)
        self.assertFalse(ids & {a.person_id for a in self.affs.values()})


if __name__=="__main__":
    unittest.main()
