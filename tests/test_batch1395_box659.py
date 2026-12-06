"""Keep Box 659 entry dates, occupations and disputed identities distinct."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1395_box659_closeout import (
    ALBERT, CORNELIA, DATE, GEORGE, HOWARD, IRWIN, LOUIS, OUT, ROSENAU,
)


class Box659Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {tuple(map(int,a.key.rsplit("-",2)[-2:])):a.person_id
                   for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [a for a in getattr(self.bundle,field) if a.person_id==self.ids[row]]

    def test_all_printed_rows_remain_separate(self):
        self.assertEqual(set(self.ids),{(399,r) for r in range(31,47)}|{(400,r) for r in range(1,8)})
        self.assertEqual(len(set(self.ids.values())),23)
        self.assertTrue(all(s.access_date==DATE for s in self.bundle.sources))

    def test_army_entries_do_not_name_employers_or_transfers(self):
        for where, date, grade in ((ALBERT,"1942-09-19","medium"),(GEORGE,"1942-03-03","high"),(HOWARD,"1943-03-03","medium")):
            with self.subTest(where=where):
                army,*occupations=self.at("affiliations",where)
                self.assertEqual((army.relationship_type,army.start_date,army.claim_confidence),("military_assignment",date,grade))
                self.assertEqual(len(occupations),0 if where==HOWARD else 1)
                self.assertTrue(all(r.organization_key is None for r in occupations))
                self.assertTrue(all(r.employer_name_status is None and not (r.immediate_pre_oss or r.last_civilian_pre_service)
                                    for r in (army,*occupations)))

    def test_rosenau_corrects_existing_record_not_new_immediate_claim(self):
        school, army = self.at("affiliations",ROSENAU)
        self.assertEqual((school.relationship_type,school.start_date,school.end_date),("student","1933","1942"))
        self.assertEqual((army.key,army.start_date),("james-rosenau-army-b820","1943-05-25"))
        self.assertFalse(army.immediate_pre_oss)
        self.assertNotIn("cryptographer",army.role_title)
        c = next(c for c in self.at("claims",ROSENAU) if c.key=="james-rosenau-army-claim-b820")
        self.assertEqual(c.claim_type,"other_pre_oss_affiliation")
        self.assertEqual(len(c.sources),5)

    def test_name_only_leads_are_private_and_field_conflict_is_not_employment(self):
        for row,status in ((CORNELIA,"withheld_low_confidence"),(LOUIS,"withheld_low_confidence"),(IRWIN,"conflicting")):
            with self.subTest(row=row):
                self.assertEqual(self.at("affiliations",row),[])
                c, = self.at("claims",row)
                self.assertEqual((c.claim_type,c.publication_status),("identity",status))
        u, = self.at("person_updates",IRWIN)
        self.assertEqual((u.identity_status,u.research_status),("conflicting","conflicting_sources"))
