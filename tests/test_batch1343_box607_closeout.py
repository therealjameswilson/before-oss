"""Box 607 regression checks for cautious historical classification."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1343_box607_closeout import ARMY, CASES, OUT, PISSIER, PITIGLIANI, PITZ


class Box607Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.rows = {int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def affiliations(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.rows[row]]

    def test_review_covers_each_printed_row(self):
        self.assertEqual(set(range(27,45)),set(self.rows))
        self.assertEqual(18,len(set(self.rows.values())))
        self.assertEqual(Counter(confirmed=2,high=1,medium=8),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
        self.assertTrue(all(a.query_text.startswith(CASES[row][4])
                            for a,row in zip(self.bundle.research_attempts,sorted(self.rows),strict=True)))

    def test_occupation_codes_not_employers(self):
        for row in ARMY:
            entry,activity = self.affiliations(row)
            self.assertEqual(ARMY[row][1],entry.start_date)
            self.assertEqual("unknown",activity.relationship_type)
            self.assertIsNone(activity.organization_key)
            self.assertIsNone(activity.employer_name_status)
        self.assertEqual([],self.affiliations(43))

    def test_pissier_archival_dates_not_service_dates(self):
        record, = self.affiliations(PISSIER)
        self.assertIsNone(record.start_date)
        self.assertIsNone(record.end_date)
        self.assertFalse(record.immediate_pre_oss)

    def test_pitigliani_overlap_does_not_create_employment(self):
        record, = self.affiliations(PITIGLIANI)
        self.assertEqual(("1942","1945"),(record.start_date,record.end_date))
        self.assertEqual("professional_affiliation",record.relationship_type)
        self.assertEqual("temporal_relation_uncertain",record.pre_oss_temporal_basis)
        self.assertFalse(record.immediate_pre_oss or record.last_civilian_pre_service)

    def test_pitz_battalion_not_immediate_and_piteri_keeps_existing_occupation(self):
        entry,transfer,command = self.affiliations(PITZ)
        self.assertEqual(("1908-09-07","1920-07-01","1940-02-10"),
                         (entry.start_date,transfer.start_date,command.start_date))
        self.assertIsNone(command.end_date)
        self.assertTrue(all(not a.immediate_pre_oss for a in (entry,transfer,command)))
        self.assertEqual([],self.affiliations(30))
