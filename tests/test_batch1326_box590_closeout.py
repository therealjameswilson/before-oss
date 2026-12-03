"""Box 590 regression checks for row coverage, chronology and identity."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1326_box590_closeout import OUT, PAULSON, PAUS, PAVA


class Box590CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=OUT.read_text(encoding="utf-8")
        cls.bundle=EvidenceBundle.model_validate_json(cls.raw)
        cls.people_by_row={int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people_by_row[k]]

    def test_all_rows_and_distinct_same_name_records(self):
        self.assertEqual(set(range(12,37)),self.people_by_row.keys())
        self.assertEqual(25,len(set(self.people_by_row.values())))

    def test_padded_and_similar_names_do_not_publish_candidate_chronologies(self):
        for k in (15,16,17,18,PAUS):
            self.assertFalse(self.roles(k))
        self.assertNotIn("1940-03-28",self.raw)

    def test_paulson_army_identity_is_confirmed_but_farm_work_qualified(self):
        army,code,reported=self.roles(PAULSON)
        self.assertEqual(("military_assignment","confirmed","high","1942-12-07"),
                         (army.relationship_type,army.identity_confidence,army.claim_confidence,army.start_date))
        self.assertFalse(army.immediate_pre_oss)
        self.assertIn("Farm mechanics",code.role_title)
        self.assertEqual(("unknown",None,"medium","publish_qualified"),
                         (reported.relationship_type,reported.organization_key,reported.claim_confidence,reported.publication_status))
        self.assertFalse(reported.last_civilian_pre_service)
        self.assertIn("different birth year",reported.research_notes)

    def test_pava_preserves_last_civilian_affiliation_id_and_separate_dates(self):
        earlier,last=self.roles(PAVA)
        self.assertEqual(("employment","high","1941-07-01",False),
                         (earlier.relationship_type,earlier.claim_confidence,earlier.start_date,earlier.last_civilian_pre_service))
        self.assertEqual(("arthur-pava-cornell-employment-b740","employment","1942-05-15",None,True),
                         (last.key,last.relationship_type,last.start_date,last.end_date,last.last_civilian_pre_service))
        self.assertFalse(last.immediate_pre_oss)
        self.assertEqual(earlier.organization_key,last.organization_key)
        station=next(org for org in self.bundle.organizations if org.key==last.organization_key)
        self.assertIsNotNone(station.organization_id)
        self.assertFalse(any("Seed" in a.role_title for a in self.roles(PAVA)))

    def test_new_claim_counts(self):
        self.assertEqual(Counter(high=2,medium=8),
                         Counter(c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1326-")))
        self.assertTrue(all(c.sources for c in self.bundle.claims))
