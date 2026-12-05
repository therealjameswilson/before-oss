"""Test the public boundary between exact evidence and Army name-only leads."""
import json
import unittest

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_name_leads import NameProbe, _probe_card
from scripts.generate_batch1391_box655_closeout import (
    ALBERT, ALFRED, BRUCE, CARL, CHARLES, DANA, DELMAR, HELMUTH, HENRY,
    LOUIS, OUT, ROESSEL, RODY,
)


class ArmyNameLeadTests(unittest.TestCase):
    def test_same_name_never_exports_private_identifier(self):
        raw = bytearray(b" " * 91)
        raw[0:8] = b"44556677"
        raw[8:24] = b"TEST JANE A     "
        raw[41:47] = b"150542"
        raw[69:72] = b"401"
        raw[-2:] = b"\r\n"
        probe = NameProbe(("TEST","JANE","A"),"44556678")
        hit = _probe_card(bytes(raw),probe)
        self.assertEqual(hit.digit_differences,1)
        self.assertEqual(hit.occupation_code,"401")
        self.assertNotIn("44556677",json.dumps(hit.__dict__))
        self.assertNotIn("44556678",repr(probe))
        self.assertIsNone(_probe_card(bytes(raw),NameProbe(("TEST","JANE","B"))))
        self.assertIsNone(_probe_card(bytes(raw),NameProbe(("TEST","JANE"))))
        self.assertIsNotNone(_probe_card(bytes(raw),NameProbe(("TEST","JANE"),require_all_tokens=False)))

    def test_short_field_is_not_treated_as_an_exact_comparison(self):
        raw = bytearray(b" " * 91)
        raw[0:8] = b"04455667"
        raw[8:20] = b"TEST FRED   "
        raw[-2:] = b"\r\n"
        hit = _probe_card(bytes(raw),NameProbe(("TEST","FRED"),"4455667"))
        self.assertIsNone(hit.digit_differences)


class Box655Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={tuple(map(int,x.key.rsplit("-",2)[1:])):x.person_id for x in cls.bundle.research_attempts}

    def at(self, field, row):
        return [r for r in getattr(self.bundle,field) if r.person_id == self.ids[row]]

    def test_complete_scope_across_two_pages(self):
        self.assertEqual(set(self.ids), {(397,r) for r in range(31,47)} | {(398,r) for r in range(1,4)})
        self.assertEqual(len(set(self.ids.values())), 19)

    def test_name_leads_do_not_replace_exact_field_conflict(self):
        for row in (HENRY,DELMAR,HELMUTH,CHARLES,ALFRED,DANA):
            with self.subTest(row=row):
                self.assertFalse(self.at("affiliations",row))
                lead, = self.at("claims",row)
                self.assertEqual((lead.claim_confidence,lead.publication_status),("low","withheld_low_confidence"))
        update, = self.at("person_updates",DELMAR)
        self.assertEqual((update.identity_status,update.research_status),("conflicting","conflicting_sources"))
        self.assertIn("one digit",update.identity_evidence)

    def test_four_exact_cards_give_categories_not_employers(self):
        for row,label in ((RODY,"Mechanics"),(ROESSEL,"Bakers"),(LOUIS,"Painters"),(ALBERT,"Chauffeurs")):
            with self.subTest(row=row):
                army,category = self.at("affiliations",row)
                self.assertEqual(army.relationship_type,"military_assignment")
                self.assertIn(label,category.role_title)
                self.assertIsNone(category.organization_key)
                self.assertFalse(category.last_civilian_pre_service)
                self.assertFalse(army.immediate_pre_oss)
                self.assertEqual(army.claim_confidence,"high" if row==ROESSEL else "medium")

    def test_bruce_transfer_and_carl_namesake(self):
        student, = self.at("affiliations",BRUCE)
        self.assertEqual((student.relationship_type,student.organization_name_as_found),("student","Pacific College"))
        self.assertIsNone(student.end_date)
        self.assertFalse(student.last_civilian_pre_service)
        self.assertFalse(self.at("affiliations",CARL))
