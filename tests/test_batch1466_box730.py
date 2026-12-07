import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1466_box730_closeout import OUT, P, ROWS, roles


class Box730ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}

    def test_distinct_attempt_for_every_filing_across_two_pages(self):
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),39)
        self.assertEqual({a.key for a in self.bundle.research_attempts},
                         {f"{P}{page}-attempt-{r}" for page,rows in ROWS.items() for r in rows})
        self.assertNotIn(6,ROWS[439])

    def test_soulier_posts_are_separate_and_only_bcra_is_immediate(self):
        earlier,immediate=roles(439,18)
        self.assertEqual(earlier["start"],"1941-03-14")
        self.assertFalse(earlier["immediate"])
        self.assertEqual(immediate["kind"],"military_assignment")
        self.assertTrue(immediate["immediate"])
        self.assertIsNone(immediate["start"])

    def test_soustelle_appointment_uses_period_museum_name(self):
        appointment,=roles(439,23)
        self.assertEqual((appointment["org"],appointment["start"]),("trocadero","1937"))
        self.assertFalse(appointment["last"])
        self.assertIsNone(self.affs["jacques-soustelle-musee-b898"].end_date)

    def test_southworth_application_does_not_imply_immediate_affiliation(self):
        self.assertFalse(self.affs["herbert-southworth-owi-b899"].immediate_pre_oss)
        self.assertFalse(self.affs["herbert-southworth-sib-b899"].last_civilian_pre_service)
        self.assertIsNone(self.affs["herbert-southworth-fis-b899"].start_date)
        self.assertEqual(roles(439,28)[0]["org"],"texas-tech")

    def test_late_padded_and_disputed_cards_do_not_supply_assignments(self):
        for p,r in ((439,8),(439,9),(439,13),(440,2)):
            self.assertFalse(roles(p,r))
        self.assertIn("activation not established",roles(439,2)[0]["role"])
        self.assertEqual(roles(439,12)[0]["start"],"1940-08-15")
