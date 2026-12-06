import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1465_box729_closeout import DISPUTED, OUT, P, ROWS, roles


class Box729ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        cls.affs={a.key:a for a in cls.bundle.affiliations}
        cls.claims={c.key:c for c in cls.bundle.claims}

    def test_every_filing_including_duplicate_names_and_outlier_has_its_own_attempt(self):
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),24)
        self.assertEqual({a.key for a in self.bundle.research_attempts},{f"{P}attempt-{r}" for page in ROWS.values() for r in page})
        self.assertEqual(ROWS[439][6][0],"Stephen S Sorota")
        self.assertEqual(ROWS[438][28][0],ROWS[438][29][0])
        self.assertEqual(ROWS[438][40][0],ROWS[438][42][0])

    def test_course_and_audit_work_are_separate_and_not_the_immediate_affiliation(self):
        study,=roles(31)
        work=self.affs["gunnar-sonsteby-gjensidige-b897"]
        self.assertEqual((study["kind"],study["end"],work.start_date),("student","1940-03-01","1940-03-26"))
        self.assertIsNone(work.end_date)
        self.assertFalse(work.immediate_pre_oss or work.last_civilian_pre_service)
        self.assertIsNone(self.affs["gunnar-sonsteby-milorg-b897"].end_date)

    def test_songy_evidence_identifies_person_without_attributing_job(self):
        self.assertEqual(self.claims[P+"songy-identity"].claim_type,"identity")
        self.assertEqual(roles(27),[])
        self.assertEqual(ROWS[438][27][3],"requires_archival_review")

    def test_reserve_dates_and_later_correspondence_do_not_become_active_duty_or_work_dates(self):
        self.assertTrue(all(not roles(r) for r in DISPUTED))
        for row in (32,44,45):
            reserve,=roles(row)
            self.assertIn("activation not established",reserve["role"])
            self.assertFalse(reserve["immediate"])
        self.assertEqual(self.affs["henry-sonagere-82nd-b897"].publication_status,"publish_qualified")
        self.assertIsNone(self.affs["henry-sonagere-82nd-b897"].end_date)
        self.assertIsNone(self.affs["karl-g-sorg-occupation-b897"].end_date)
