import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1102_illinois_faculty as batch


class IllinoisFacultyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.payload)

    def test_two_first_reviews_and_one_followup_are_reproducible(self):
        self.assertEqual(json.loads(batch.OUTPUT.read_text(encoding="utf-8")), self.payload)
        self.assertEqual({a.person_id: a.attempt_number for a in self.bundle.research_attempts},
                         {batch.HANKS: 1, batch.HANS: 1, batch.COZZENS: 4})

    def test_leave_for_oss_and_resignation_are_distinct(self):
        a = {aff.person_id: aff for aff in self.bundle.affiliations}
        self.assertEqual(set(a), {batch.HANKS, batch.COZZENS})
        self.assertEqual({v.organization_key for v in a.values()}, {self.bundle.organizations[0].key})
        self.assertTrue(a[batch.COZZENS].immediate_pre_oss)
        self.assertEqual(a[batch.COZZENS].pre_oss_temporal_basis, "explicit_immediate")
        self.assertIsNone(a[batch.COZZENS].end_date)
        self.assertFalse(a[batch.HANKS].immediate_pre_oss)
        self.assertEqual(a[batch.HANKS].end_date, "1942-09-01")
        self.assertTrue(all(not v.last_civilian_pre_service for v in a.values()))

    def test_short_name_collision_does_not_assign_school_or_employment(self):
        hans = [claim for claim in self.bundle.claims if claim.person_id == batch.HANS]
        self.assertEqual(len(hans), 1)
        self.assertEqual(hans[0].publication_status, "withheld_low_confidence")
        self.assertIsNone(hans[0].affiliation_key)
