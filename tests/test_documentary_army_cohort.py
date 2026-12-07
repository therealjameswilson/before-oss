import unittest

from scripts.verify_documentary_army_cohort import _verify_existing_links


class DocumentaryCohortLinkTests(unittest.TestCase):
    """An approved repeated filing is still two immutable index rows."""

    @staticmethod
    def row(row_number, person, field):
        return (468, row_number, "Example P Person", "", "", "fixture", "high_confidence",
                f"source-{row_number}", person, "Person", "Example", "P", None, field)

    def test_unlisted_repeated_link_fails_closed(self):
        rows = [self.row(19, "one", "12345678"), self.row(20, "one", "12345678")]
        self.assertFalse(_verify_existing_links(rows, frozenset()))

    def test_explicit_repeated_link_with_agreeing_field_passes(self):
        rows = [self.row(19, "one", "12345678"), self.row(20, "one", "12345678")]
        expected = frozenset({frozenset({(468, 19), (468, 20)})})
        self.assertTrue(_verify_existing_links(rows, expected))

    def test_explicit_repeat_requires_nonempty_agreeing_field(self):
        expected = frozenset({frozenset({(468, 19), (468, 20)})})
        for fields in (("", ""), ("12345678", "87654321")):
            with self.subTest(fields=fields):
                rows = [self.row(19, "one", fields[0]), self.row(20, "one", fields[1])]
                self.assertFalse(_verify_existing_links(rows, expected))

    def test_changed_person_link_invalidates_declared_repeat(self):
        rows = [self.row(19, "one", "12345678"), self.row(20, "two", "12345678")]
        expected = frozenset({frozenset({(468, 19), (468, 20)})})
        self.assertFalse(_verify_existing_links(rows, expected))
        self.assertTrue(_verify_existing_links(rows, frozenset()))
