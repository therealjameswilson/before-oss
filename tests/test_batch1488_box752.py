import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1488_box752_closeout import OCCS, OUT, P


class Box752ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.a = {x.key: x for x in b.affiliations}
        cls.c = {x.key: x for x in b.claims}
        cls.s = {x.key: x for x in b.sources}
        cls.r = {x.key: x for x in b.research_attempts}
        cls.u = {x.person_id: x for x in b.person_updates}

    def test_campbell_work_is_verified_not_an_immediate_oss_transfer(self):
        a = self.a["george-strawbridge-campbell-b924"]
        self.assertEqual(a.start_date, "1940")
        self.assertIsNone(a.end_date)
        self.assertIsNone(a.role_title)
        self.assertTrue(a.last_civilian_pre_service)
        self.assertFalse(a.immediate_pre_oss)
        self.assertEqual(a.claim_confidence, "high")
        c = self.c["prewar-george-strawbridge-campbell-b924"]
        self.assertTrue(any(self.s[x.source_key].title == "George Strawbridge Joins Aero as Majority Stockholder"
                            for x in c.sources if x.support_type == "supports"))

    def test_concurrent_law_and_state_tax_roles_are_not_forced_into_sequence(self):
        a = self.a["irving-strasmich-ri-taxation-b923"]
        self.assertEqual(a.relationship_type, "government_assignment")
        b = self.a["irving-strasmich-law-practice-b923"]
        self.assertEqual(b.relationship_type, "unknown")
        self.assertIsNone(b.organization_name_as_found)
        for item in (a,b):
            self.assertFalse(item.last_civilian_pre_service or item.immediate_pre_oss)
            self.assertIsNone(item.end_date)

    def test_coded_occupations_have_no_appointment_end_and_no_named_firms(self):
        self.assertEqual(len(self.r), 27)
        self.assertEqual(len(OCCS), 10)
        for stem, batch in OCCS.values():
            item = self.a[f"{stem}-occupation-{batch}"]
            self.assertIsNone(item.end_date)
            self.assertIsNone(item.organization_name_as_found)
            self.assertIn(item.relationship_type, {"student", "unknown"})
        for row in (12,26,28):
            pid = self.r[P+f"p452-attempt-{row}"].person_id
            self.assertFalse(any(x.person_id == pid for x in self.a.values()))

    def test_alias_inventory_does_not_establish_military_chronology(self):
        self.assertIn("dossier 2536", self.s[P+"p452-bcra"].locator)
        a = self.a["jean-strauss-free-french-b923"]
        self.assertIsNone(a.end_date)
        self.assertEqual(a.claim_confidence, "medium")
        v = self.a[P+"p452-13-1"]
        self.assertEqual(v.relationship_type, "volunteer")
        self.assertFalse(v.last_civilian_pre_service or v.immediate_pre_oss)
