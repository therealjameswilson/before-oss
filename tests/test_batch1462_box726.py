import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1462_box726_closeout import OUT, P, ROWS, roles


class Box726ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_each_filing_has_its_own_attempt(self):
        attempts=self.bundle.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}),31)
        self.assertEqual({a.key for a in attempts},{f"{P}p{g}-attempt-{r}" for g,r in ROWS})

    def test_no_intake_from_collision_or_post_oss_card(self):
        for pos in ((436,25),(436,39)):
            self.assertEqual(roles(pos),[])
        claims={c.key:c for c in self.bundle.claims}
        self.assertEqual(claims["identity-page436-row39-b893"].publication_status,"conflicting")
        self.assertEqual(claims["occupation-frank-g-smolinski-b893"].publication_status,"withheld_low_confidence")
        self.assertIn("1946-01-18",claims["identity-page436-row25-b893"].temporal_assessment)

    def test_smyser_reserve_and_degree_are_not_one_period_of_attendance(self):
        intake,=roles((436,46))
        degree,=(a for a in self.bundle.affiliations if a.key=="richard-d-smyser-penn-state-b893")
        self.assertIn("Reserve Corps",intake["role"])
        self.assertEqual((degree.relationship_type,degree.end_date),("student","1944"))
        self.assertIsNone(degree.start_date)
        self.assertEqual(degree.pre_oss_temporal_basis,"temporal_relation_uncertain")

    def test_employment_civic_speaking_and_professional_chair_are_distinct(self):
        berkeley,=(a for a in self.bundle.affiliations if a.key=="howard-mcgaw-smyth-uc-berkeley-b894")
        self.assertEqual(berkeley.relationship_type,"employment")
        self.assertFalse(berkeley.immediate_pre_oss or berkeley.last_civilian_pre_service)
        talk,=roles((436,35))
        chair,=roles((437,1))
        self.assertEqual(talk["basis"],"temporal_relation_uncertain")
        self.assertEqual(talk["kind"],"professional_affiliation")
        self.assertEqual(chair["start"],"1940-12-29")
        self.assertFalse(chair["immediate"] or chair["last"])
