import unittest

from scripts.census_reviewed_army_names import census


def record(name):
    return b"X" * 8 + name.ljust(24).encode() + b" " * 57 + b"\r\n"


class NameCensusTest(unittest.TestCase):
    def test_suffix_and_middle_are_independent(self):
        result = census(
            [(5, "Mc Name", "Ann", "J", "Jr."), (6, "Mc Name", "Ann", None, None)],
            [record(name) for name in ("MC NAME ANN J JR", "MC NAME ANN J", "MC NAME ANN SR",
             "MC NAME ANN NMI JR", "MC NAME ANN D JR", "MC NAME ANNA J JR")],
        )
        self.assertEqual(result["counts_by_printed_row"],
                         {5: {"middle_agrees": 2, "middle_absent": 2, "middle_differs": 1},
                          6: {"index_lacks_middle": 5}})
        self.assertEqual(result["suffix_counts_by_printed_row"],
                         {5: {"suffix_agrees": 3, "both_agree": 1, "suffix_absent": 1, "suffix_differs": 1}})
        self.assertEqual(result["army_records_audited"], 6)
        self.assertNotIn("MC NAME", str(result))

    def test_rejects_truncated_records(self):
        with self.assertRaisesRegex(ValueError, "ordinal 1"):
            census([], [b"x"])

    def test_v_middle_initial_is_not_a_roman_numeral_suffix(self):
        result = census(
            [(42, "Kelly", "William", "V", None), (43, "Kelly", "William", "R", "V")],
            [record("KELLY WILLIAM V"), record("KELLY WILLIAM R V")],
        )
        self.assertEqual(result["counts_by_printed_row"][42], {"middle_agrees": 1, "middle_differs": 1})
        self.assertEqual(result["suffix_counts_by_printed_row"][43],
                         {"suffix_absent": 1, "suffix_agrees": 1, "both_agree": 1})
