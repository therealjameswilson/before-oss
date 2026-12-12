"""Test Box 836's temporal distinctions and retained unresolved filings."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1574_box836_closeout import OUT, P, PRIOR_ATTEMPTS, ROWS


class Box836EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={a.key:a for a in b.research_attempts}
        cls.updates={u.person_id:u for u in b.person_updates}
        cls.aff={a.key:a for a in b.affiliations}
        cls.claims={c.key:c for c in b.claims}

    def test_every_printed_filing_receives_a_checkpoint(self):
        self.assertEqual(len(self.updates),44)
        self.assertEqual(set(self.attempts),{f"{P}p{p}-attempt-{r}" for p,r in ROWS})
        for p,r in ROWS:
            self.assertEqual(self.attempts[f"{P}p{p}-attempt-{r}"].attempt_number,PRIOR_ATTEMPTS.get((p,r),1)+1)

    def test_coi_detail_and_civilian_diplomatic_employment_stay_separate(self):
        coi=self.aff[P+"46-1"]
        state=self.aff["john-wiley-state-candidate-b1013"]
        self.assertEqual(coi.relationship_type,"government_assignment")
        self.assertTrue(coi.immediate_pre_oss)
        self.assertFalse(coi.last_civilian_pre_service)
        self.assertTrue(state.last_civilian_pre_service)
        self.assertEqual(state.relationship_type,"employment")
        self.assertIsNone(state.end_date)
        self.assertEqual(self.claims["john-wiley-state-candidate-identity-b1013"].claim_confidence,"high")

    def test_overlapping_appointments_do_not_create_departure_dates(self):
        museum=self.aff["c-martin-wilbur-field-museum"]
        self.assertTrue(museum.immediate_pre_oss)
        self.assertIsNone(museum.end_date)
        penn=self.aff["heinrich-wieschhoff-penn-museum-b1013"]
        self.assertFalse(penn.immediate_pre_oss)
        self.assertFalse(penn.last_civilian_pre_service)
        self.assertIsNone(penn.end_date)
        self.assertEqual(self.aff[P+"8-1"].organization_name_as_found,"Afrika-Archiv der Universität Frankfurt")
        self.assertIsNone(self.aff["frederick-wight-naval-reserve-b1013"].end_date)

    def test_observation_does_not_create_a_job_or_overwrite_wigner_correction(self):
        wigner=self.attempts[P+"p503-attempt-20"].person_id
        self.assertEqual(self.updates[wigner].research_status,"requires_archival_review")
        self.assertFalse(any(a.person_id==wigner for a in self.aff.values()))
        self.assertFalse(any(c.person_id==wigner for c in self.claims.values()))
        original_category=self.aff["lawrence-l-wilbur-jr-army-occupation-b1013"]
        self.assertEqual(original_category.occupation,"actor or actress")
        self.assertIsNone(original_category.end_date)
        self.assertIsNone(original_category.organization_key)

    def test_harvard_and_charitable_board_are_different_relationships(self):
        self.assertEqual(self.aff["payson-wild-harvard-b1013"].pre_oss_temporal_basis,"documented_prewar")
        self.assertFalse(self.aff["payson-wild-harvard-b1013"].immediate_pre_oss)
        self.assertEqual(self.aff[P+"37-2"].relationship_type,"professional_affiliation")
        self.assertEqual(self.aff[P+"11-2"].relationship_type,"student")
        self.assertEqual(self.aff["louis-wiesner-harvard-b1013"].relationship_type,"employment")


if __name__=="__main__":
    unittest.main()
