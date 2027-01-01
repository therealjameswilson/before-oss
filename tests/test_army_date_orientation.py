import unittest

from scripts.audit_army_date_orientation import date_pattern, reversed_candidate
from scripts.audit_army_date_orientation import timestamp_description


class ArmyDateAuditTests(unittest.TestCase):
    def test_fixed_width_date_order(self):
        self.assertEqual(reversed_candidate("080743"), ("1943-07-08", "1943-08-07"))
        self.assertIsNone(reversed_candidate("130642"))
        self.assertIsNone(reversed_candidate("080843"))
        self.assertIsNone(reversed_candidate("320143"))

    def test_unambiguous_text_forms_only(self):
        pattern = date_pattern("1943-08-07")
        for value in ("August 7, 1943", "7 August 1943", "Aug. 7 1943", "1943-08-07"):
            self.assertIsNotNone(pattern.search(value))
        for value in ("7/8/1943", "1943-07-08", "August 17, 1943", "August 1943"):
            self.assertIsNone(pattern.search(value))

    def test_temporal_gate_after_date_correction(self):
        _, basis, _ = timestamp_description("1942-03-12", "enlistment")
        self.assertEqual(basis, "documented_prewar")
        label, basis, note = timestamp_description("1942-12-03", "enlisted_reserve_corps")
        self.assertEqual(basis, "temporal_relation_uncertain")
        self.assertEqual(label, "Army Reserve Corps entry")
        self.assertNotIn("predates", note)
