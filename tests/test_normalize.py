from __future__ import annotations

import unittest

from oss_research.normalize import (
    classify_personnel,
    normalize_name,
    normalize_serial,
)


class NormalizeTests(unittest.TestCase):
    def test_suffix_in_first_name_column(self) -> None:
        result = normalize_name("Young", "Gerald, Jr.", "S")
        self.assertEqual(result.display_name, "Gerald S Young Jr.")
        self.assertEqual(result.suffix, "Jr.")

    def test_suffix_in_last_name_column(self) -> None:
        result = normalize_name("Kruse, Jr.", "John", "H")
        self.assertEqual(result.display_name, "John H Kruse Jr.")
        self.assertEqual(result.last_name, "Kruse")

    def test_suffix_in_middle_column(self) -> None:
        result = normalize_name("Maxson", "Raymond", "J Jr")
        self.assertEqual(result.display_name, "Raymond J Maxson Jr.")
        self.assertEqual(result.middle, "J")

    def test_duplicate_suffix_across_printed_columns_is_normalized_once(self) -> None:
        result = normalize_name("Bergman", "Justin, Jr.", "Jr.")
        self.assertEqual(result.display_name, "Justin Bergman Jr.")
        self.assertEqual(result.first_name, "Justin")
        self.assertIsNone(result.middle)
        self.assertEqual(result.suffix, "Jr.")
        self.assertIn("raw cells remain unchanged", result.notes or "")

    def test_apostrophe_and_hyphen_are_searchable(self) -> None:
        result = normalize_name("O'Neil-Smith", "Anne-Marie", "E")
        self.assertEqual(result.normalized_name, "ANNE MARIE E O NEIL SMITH")

    def test_civilian_grade_is_not_an_officer(self) -> None:
        result = classify_personnel("Caf-11", None)
        self.assertEqual(
            result.category, "civilian_professional_or_administrative_grade"
        )
        self.assertFalse(result.commissioned_officer)

    def test_printed_civ_status_is_civilian_and_not_an_officer(self) -> None:
        result = classify_personnel("Civ.", None)
        self.assertEqual(result.rank_normalized, "CIV")
        self.assertEqual(
            result.category, "civilian_professional_or_administrative_grade"
        )
        self.assertFalse(result.commissioned_officer)

    def test_printed_civilian_status_is_civilian_and_not_an_officer(self) -> None:
        result = classify_personnel("Civilian", None)
        self.assertEqual(result.rank_normalized, "CIVILIAN")
        self.assertEqual(
            result.category, "civilian_professional_or_administrative_grade"
        )
        self.assertFalse(result.commissioned_officer)

    def test_usnr_note_classifies_ambiguous_captain_as_naval_officer(self) -> None:
        result = classify_personnel("Capt.", "USNR")
        self.assertEqual(result.rank_normalized, "CAPT")
        self.assertEqual(result.category, "commissioned_naval_officer")
        self.assertTrue(result.commissioned_officer)
        self.assertIn("notes", result.note or "")

    def test_unknown_rank_stays_unknown(self) -> None:
        result = classify_personnel("WAE", None)
        self.assertEqual(result.category, "unknown_or_indeterminate")
        self.assertIsNone(result.commissioned_officer)
        self.assertIn("preserved", result.note or "")

    def test_foreign_note_does_not_silently_disappear(self) -> None:
        result = classify_personnel("S/Lt", "French")
        self.assertEqual(result.category, "foreign_or_allied_military_personnel")
        self.assertTrue(result.allied_or_foreign)

    def test_coast_guard_note_overrides_generic_lieutenant_category(self) -> None:
        result = classify_personnel("Lt", "Coast G")
        self.assertEqual(result.category, "commissioned_coast_guard_officer")
        self.assertTrue(result.commissioned_officer)
        self.assertFalse(result.allied_or_foreign)

    def test_usn_suffix_classifies_lieutenant_as_naval_officer(self) -> None:
        result = classify_personnel("LT USN", None)
        self.assertEqual(result.rank_normalized, "LT USN")
        self.assertEqual(result.category, "commissioned_naval_officer")
        self.assertTrue(result.commissioned_officer)
        self.assertIn("USN", result.note or "")

    def test_usnr_suffix_classifies_lieutenant_as_naval_officer(self) -> None:
        result = classify_personnel("Lt USNR", None)
        self.assertEqual(result.rank_normalized, "LT USNR")
        self.assertEqual(result.category, "commissioned_naval_officer")
        self.assertTrue(result.commissioned_officer)

    def test_spaced_seaman_second_class_variant_is_naval_enlisted(self) -> None:
        result = classify_personnel("S2 C", None)
        self.assertEqual(result.rank_normalized, "S 2/C")
        self.assertEqual(result.category, "enlisted_naval_personnel")
        self.assertFalse(result.commissioned_officer)

    def test_first_sergeant_is_army_enlisted(self) -> None:
        result = classify_personnel("1st Sgt", None)
        self.assertEqual(result.rank_normalized, "1ST SGT")
        self.assertEqual(result.category, "enlisted_army_personnel")
        self.assertFalse(result.commissioned_officer)

    def test_printed_first_sergeant_slash_variant_is_army_enlisted(self) -> None:
        result = classify_personnel("1/SGT", None)
        self.assertEqual(result.rank_normalized, "1ST SGT")
        self.assertEqual(result.category, "enlisted_army_personnel")
        self.assertFalse(result.commissioned_officer)

    def test_compact_lieutenant_colonel_is_army_officer(self) -> None:
        result = classify_personnel("LtCol", None)
        self.assertEqual(result.rank_normalized, "LT COL")
        self.assertEqual(result.category, "commissioned_army_officer")
        self.assertTrue(result.commissioned_officer)

    def test_printed_2d_lt_variant_is_army_second_lieutenant(self) -> None:
        result = classify_personnel("2D LT", None)
        self.assertEqual(result.rank_normalized, "2ND LT")
        self.assertEqual(result.category, "commissioned_army_officer")
        self.assertTrue(result.commissioned_officer)

    def test_cpt_variant_is_normalized_as_army_captain(self) -> None:
        result = classify_personnel("Cpt", None)
        self.assertEqual(result.rank_normalized, "CAPT")
        self.assertEqual(result.category, "commissioned_army_officer")
        self.assertTrue(result.commissioned_officer)

    def test_fully_spelled_major_is_army_officer(self) -> None:
        result = classify_personnel("Major", None)
        self.assertEqual(result.rank_normalized, "MAJOR")
        self.assertEqual(result.category, "commissioned_army_officer")
        self.assertTrue(result.commissioned_officer)

    def test_hyphenated_army_enlisted_variants_are_normalized(self) -> None:
        for printed_rank, normalized_rank in (
            ("T-Sgt", "T/SGT"),
            ("S-Sgt", "S/SGT"),
            ("Tec-4", "TEC 4"),
        ):
            with self.subTest(printed_rank=printed_rank):
                result = classify_personnel(printed_rank, None)
                self.assertEqual(result.rank_normalized, normalized_rank)
                self.assertEqual(result.category, "enlisted_army_personnel")
                self.assertFalse(result.commissioned_officer)

    def test_slash_army_technician_grades_are_normalized(self) -> None:
        for printed_rank, normalized_rank in (
            ("T/3", "T-3"),
            ("T/4", "T-4"),
            ("T/5", "T-5"),
        ):
            with self.subTest(printed_rank=printed_rank):
                result = classify_personnel(printed_rank, None)
                self.assertEqual(result.rank_normalized, normalized_rank)
                self.assertEqual(result.category, "enlisted_army_personnel")
                self.assertFalse(result.commissioned_officer)

    def test_space_separated_staff_sergeant_is_army_enlisted(self) -> None:
        result = classify_personnel("S SGT", None)
        self.assertEqual(result.rank_normalized, "S/SGT")
        self.assertEqual(result.category, "enlisted_army_personnel")
        self.assertFalse(result.commissioned_officer)

    def test_chief_storekeeper_is_naval_enlisted(self) -> None:
        result = classify_personnel("CSK", None)
        self.assertEqual(result.rank_normalized, "CSK")
        self.assertEqual(result.category, "enlisted_naval_personnel")
        self.assertFalse(result.commissioned_officer)

    def test_pharmacists_mate_variants_are_naval_enlisted(self) -> None:
        for printed_rank, normalized_rank in (
            ("PhM 1/c USNR", "PHM 1/C USNR"),
            ("PHM1C", "PHM 1/C"),
            ("PHM1 C", "PHM 1/C"),
        ):
            with self.subTest(printed_rank=printed_rank):
                result = classify_personnel(printed_rank, None)
                self.assertEqual(result.rank_normalized, normalized_rank)
                self.assertEqual(result.category, "enlisted_naval_personnel")
                self.assertFalse(result.commissioned_officer)

    def test_compact_radioman_second_class_is_naval_enlisted(self) -> None:
        for printed_rank in ("RM2/c", "RM2c"):
            with self.subTest(printed_rank=printed_rank):
                result = classify_personnel(printed_rank, None)
                self.assertEqual(result.rank_normalized, "RM 2/C")
                self.assertEqual(result.category, "enlisted_naval_personnel")
                self.assertFalse(result.commissioned_officer)

    def test_motor_machinist_mate_accepts_only_unambiguous_grades(self) -> None:
        for raw, expected in (("MoMM3", "MOMM 3/C"), ("MoMM 1", "MOMM 1/C"),
                              ("MoMM2/c USNR", "MOMM 2/C USNR")):
            with self.subTest(raw=raw):
                result = classify_personnel(raw, None)
                self.assertEqual(result.rank_normalized, expected)
                self.assertEqual(result.category, "enlisted_naval_personnel")
                self.assertFalse(result.commissioned_officer)
        for raw in ("MOMMI", "MOMM4", "MOMM"):
            with self.subTest(ambiguous=raw):
                self.assertEqual(classify_personnel(raw, None).category, "unknown_or_indeterminate")
        self.assertEqual(classify_personnel("MoMM3", "Coast G").category, "enlisted_coast_guard_personnel")

    def test_lieutenant_commander_variants_are_naval_officers(self) -> None:
        for printed_rank, normalized_rank in (
            ("Lt CMD", "LT CMD"),
            ("LT COM", "LT COM"),
            ("Lt Cmdr", "LT CMDR"),
        ):
            with self.subTest(printed_rank=printed_rank):
                result = classify_personnel(printed_rank, None)
                self.assertEqual(result.rank_normalized, normalized_rank)
                self.assertEqual(result.category, "commissioned_naval_officer")
                self.assertTrue(result.commissioned_officer)

    def test_printed_cmdr_is_naval_officer(self) -> None:
        result = classify_personnel("Cmdr", None)
        self.assertEqual(result.rank_normalized, "CMDR")
        self.assertEqual(result.category, "commissioned_naval_officer")
        self.assertTrue(result.commissioned_officer)

    def test_serial_normalization_preserves_prefix(self) -> None:
        self.assertEqual(normalize_serial("RA 3389449"), "RA3389449")


if __name__ == "__main__":
    unittest.main()
