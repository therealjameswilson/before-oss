import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1463_box727_closeout import OUT, P, ROWS, roles


class Box727ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_each_filing_including_the_two_name_pairs_has_its_own_attempt(self):
        attempts=self.bundle.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}),39)
        self.assertEqual({a.key for a in attempts},{f"{P}attempt-{r}" for r in ROWS})
        self.assertEqual(ROWS[12][0],"Paul C Snodgrass")
        self.assertEqual(ROWS[14][0],"Paul C Snodgress")

    def test_two_sobecki_appointments_are_dated_but_neither_is_immediate(self):
        earlier,captain=roles(37)
        self.assertEqual((earlier["start"],captain["start"]),("1921","1936"))
        self.assertEqual(earlier["support"],("pol-order","pol-register"))
        self.assertTrue(all(a["kind"]=="military_assignment" and not a["immediate"] for a in (earlier,captain)))

    def test_variants_conflicts_and_post_oss_entry_are_distinct(self):
        self.assertTrue(roles(6))
        self.assertFalse(roles(21) or roles(22) or roles(29))
        claims={c.key:c for c in self.bundle.claims}
        self.assertEqual(claims["occupation-arthur-l-snyder-b894"].publication_status,"withheld_low_confidence")
        self.assertEqual(claims[P+"john-t-name-conflict"].publication_status,"conflicting")
        self.assertEqual(claims[P+"julian-sobiechowski-identity"].publication_status,"published")
        self.assertEqual(roles(38),[])

    def test_training_and_study_are_not_employment(self):
        affs={a.key:a for a in self.bundle.affiliations}
        training=affs["jacques-snyder-army-air-corps-language-school-b895"]
        self.assertEqual(training.pre_oss_temporal_basis,"probable_immediate")
        self.assertIsNone(training.start_date)
        self.assertIsNone(training.end_date)
        self.assertEqual(roles(19)[0]["kind"],"student")
        self.assertEqual(affs["william-snower-harvard-college-b894"].end_date,"1943")
