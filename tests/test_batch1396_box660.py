"""Preserve Box 660’s employer, education, military, and identity boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1396_box660_closeout import ENTRY_CARDS, FRANZ, JOHN, LEADS, OUT


class Box660Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [item for item in getattr(self.bundle,field) if item.person_id==self.ids[row]]

    def test_every_printed_filing_reviewed_once(self):
        self.assertEqual(list(self.ids),list(range(8,30)))
        self.assertEqual(len(set(self.ids.values())),22)

    def test_last_civilian_job_and_latest_army_assignment_stay_separate(self):
        florence,berlin,oxford,cook,huc,astp = self.at("affiliations",FRANZ)
        self.assertEqual((florence.organization_name_as_found,florence.start_date),("Landschulheim Florenz","1936"))
        self.assertEqual((berlin.start_date,berlin.end_date),("1937","1938"))
        self.assertEqual((oxford.relationship_type,oxford.employer_name_status),("professional_affiliation",None))
        self.assertEqual((cook.start_date,cook.state_or_region),("1943-05-17","New Jersey"))
        self.assertTrue(huc.last_civilian_pre_service and not huc.immediate_pre_oss)
        self.assertTrue(astp.immediate_pre_oss and not astp.last_civilian_pre_service)
        self.assertEqual((astp.pre_oss_temporal_basis,astp.city,astp.start_date),("probable_immediate",None,None))

    def test_unidentified_army_roles_do_not_become_named_employers(self):
        for row in ENTRY_CARDS:
            army,occupation = self.at("affiliations",row)
            self.assertEqual(army.claim_confidence,"medium")
            self.assertIsNone(occupation.organization_key)
            self.assertIsNone(occupation.employer_name_status)
            self.assertFalse(army.immediate_pre_oss or occupation.last_civilian_pre_service)
        for row in LEADS:
            self.assertEqual(self.at("affiliations",row),[])
            lead, = self.at("claims",row)
            self.assertEqual(lead.publication_status,"withheld_low_confidence")

    def test_rosenfield_keeps_supported_roles_but_not_the_conflicting_date(self):
        school,army = self.at("affiliations",JOHN)
        self.assertEqual(school.relationship_type,"student")
        self.assertEqual(school.identity_confidence,"high_confidence")
        self.assertIsNone(school.end_date)
        self.assertIsNone(army.start_date)
        conflict, = [c for c in self.at("claims",JOHN) if c.publication_status=="conflicting"]
        self.assertIn("1924",conflict.claim_text)
        self.assertEqual(len(conflict.sources),4)
        identity = next(c for c in self.at("claims",JOHN) if c.key=="identity-john-rosenfield-b820")
        self.assertEqual(identity.claim_confidence,"high")
