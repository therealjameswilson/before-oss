import unittest

from scripts.discover_preoss_federal_register import index_entries, keys


class FederalRegisterDiscoveryTest(unittest.TestCase):
    def test_transcribes_register_locator_and_wrapped_references(self):
        page = "INDEX OF PERSONS LISTED\nAbbot, Charles G .230,'\n236, 250,251\nVan Arkel, Gerhard P... 243\n"
        self.assertEqual(list(index_entries(page, 290)), [
            ("Abbot", "Charles G", (230, 236, 250, 251)),
            ("Van Arkel", "Gerhard P", (243,)),
        ])

    def test_excludes_pagination_non_names_and_out_of_range_references(self):
        page = "Page\n287\n[Senators are shown on pp. 1 and 2]\nPratt, George O 999\nSmith, W. A. 43\n"
        self.assertEqual(list(index_entries(page, 290)), [])

    def test_preserves_initial_and_suffix_differences(self):
        self.assertEqual(keys("Van Arkel", "Gerhard P.")[1], keys("Van-Arkel", "Gerhard Peter")[1])
        self.assertNotEqual(keys("Pratt", "George O.")[1], keys("Pratt", "George T.")[1])
        self.assertNotEqual(keys("Arkel", "Gerhard P.")[1], keys("Van Arkel", "Gerhard P.")[1])
        self.assertNotEqual(keys("Barnes", "Cecil W., Jr.")[1], keys("Barnes", "Cecil W.")[1])

    def test_title_and_spelling_not_automatically_repaired(self):
        self.assertEqual(keys("Wanvig", "Col. Harry F.")[1], keys("Wanvig", "Harry F.")[1])
        self.assertNotEqual(keys("Boettger", "Carlos W")[1], keys("Bottger", "Carlos W")[1])


if __name__ == "__main__":
    unittest.main()
