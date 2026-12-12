import unittest

from oss_research.sources.army_name_leads import NameLead, NameProbeResult
from scripts.verify_documentary_army_cohort import (
    _verify_comparison_plan, _verify_existing_links, _verify_literal_observations,
)


class DocumentaryCohortPlanTests(unittest.TestCase):
    def test_shared_match_must_be_declared(self):
        row = (1, 2)
        scope = {row: {"shared_identifier": True, "comparison_basis": "exact_eight_digit"}}
        self.assertTrue(_verify_comparison_plan(scope, {row}, set(), set(), {row}))
        self.assertFalse(_verify_comparison_plan(scope, {row}, set(), set(), set()))
        self.assertFalse(_verify_comparison_plan(scope, set(), set(), set(), {row}))
        self.assertFalse(_verify_comparison_plan(scope, {row}, set(), {row}, {row}))


class DocumentaryLiteralObservationTests(unittest.TestCase):
    def test_pin_checks_date_category_and_layout_without_assigning_identity(self):
        pos = (1, 2)
        lead = NameLead("EXAMPLE PERSON", "250141", "enlistment", "", "", "736", None)
        verified = {pos: NameProbeResult((lead,), False)}
        self.assertTrue(_verify_literal_observations(verified, {pos: (("1941-01-25", "736", "enlistment"),)}))
        self.assertFalse(_verify_literal_observations(verified, {pos: (("1941-01-03", "736", "enlistment"),)}))
        self.assertFalse(_verify_literal_observations(verified, {pos: (("1941-01-25", "992", "enlistment"),)}))
        self.assertFalse(_verify_literal_observations(verified, {pos: (("1941-01-25", "736", "enlisted_reserve_corps"),)}))
        self.assertFalse(_verify_literal_observations({}, {pos: (("1941-01-25", "736", "enlistment"),)}))
        saturated = {pos: NameProbeResult((), True)}
        self.assertFalse(_verify_literal_observations(saturated, {pos: (("1941-01-25", "736", "enlistment"),)}))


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
