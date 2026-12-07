import unittest

from scripts.audit_army_student_timing import date_disposition


class ArmyStudentTimingTests(unittest.TestCase):
    def test_before_month_is_flagged(self):
        self.assertEqual(date_disposition(["Army intake 1943-02-08", None, "1943-02-08"]),
                         ("before_may_1943_screening_cutoff", "1943-02-08"))

    def test_screening_month_is_kept_separate(self):
        self.assertEqual(date_disposition(["1943-05-12"]), ("may_1943_screening_month", "1943-05-12"))
        self.assertEqual(date_disposition(["1943-06-01"]), ("after_may_1943_screening_cutoff", "1943-06-01"))

    def test_missing_invalid_partial_or_multiple_dates_are_not_guessed(self):
        self.assertEqual(date_disposition(["1943-02-30", "1943-02", None]), ("intake_date_not_found", None))
        self.assertEqual(date_disposition(["1943-02-08", "1943-11-04"]), ("multiple_dates_require_review", None))
