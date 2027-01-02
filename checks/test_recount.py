"""Try the rules on made-up rows with known answers.

Run:  py -m unittest discover checks
"""
import datetime as dt
import unittest
from pathlib import Path

from recounting.daily_rows import DayRow
from recounting.figures import most_serious
from recounting.read_files import Learner, class_date, file_date, minutes, tidy
from recounting.rule import Judged, Signs, attended, judge, on_list, seriousness

LEARNER = Learner("Any track", "learner@example.com")
MONDAY = dt.date(2024, 8, 5)
WEEK = dt.timedelta(weeks=1)


def days(weeks, attended_days, took_part_days):
    """Five class days a week. The learner attends and takes part on the first days of each week."""
    return [DayRow(LEARNER, MONDAY + week * WEEK + dt.timedelta(days=day), week + 1, int(day < attended_days), int(day < took_part_days))
            for week in range(weeks) for day in range(5)]


class Reading(unittest.TestCase):
    def test_both_ways_of_writing_a_length(self):
        self.assertEqual(minutes("66"), 66)
        self.assertEqual(minutes("1:46:00"), 106)

    def test_a_length_nobody_can_read_is_not_zero(self):
        for text in ("", "abc", "1h 46m", "1:46"):
            self.assertIsNone(minutes(text))

    def test_case_and_spaces_do_not_matter(self):
        self.assertEqual(tidy("  Ama   MENSAH "), "ama mensah")

    def test_day_comes_before_month(self):
        self.assertEqual(class_date("05-Aug-2024"), MONDAY)

    def test_a_file_name_that_is_not_a_date_stops_with_a_clear_line(self):
        self.assertEqual(file_date(Path("Week 1/05-Aug-2024.csv")), MONDAY)
        with self.assertRaises(SystemExit) as stop:
            file_date(Path("Week 10/final class.csv"))
        self.assertEqual(stop.exception.code, "ERROR: Week 10/final class.csv does not have a date as its name, such as 05-Aug-2024.csv")


class ThirtyMinutes(unittest.TestCase):
    def test_exactly_thirty_is_not_attended(self):
        self.assertEqual([attended(30), attended(30.5), attended(None)], [0, 1, None])


class CallList(unittest.TestCase):
    def test_two_low_signs_put_a_learner_on_the_list(self):
        self.assertTrue(on_list(judge(days(3, 3, 4), [(MONDAY, 90)], MONDAY + 2 * WEEK)))

    def test_one_low_sign_does_not(self):
        self.assertFalse(on_list(judge(days(3, 3, 5), [(MONDAY, 90)], MONDAY + 2 * WEEK)))

    def test_nobody_is_judged_before_three_weeks(self):
        self.assertFalse(on_list(judge(days(2, 0, 0), [(MONDAY, 0)], MONDAY + WEEK)))

    def test_a_value_on_the_limit_is_not_low(self):
        self.assertFalse(judge(days(3, 5, 5), [(MONDAY, 40)], MONDAY + 2 * WEEK).low.score)

    def test_only_the_last_three_weeks_count(self):
        case = judge(days(4, 5, 5), [(MONDAY, 0), (MONDAY + 3 * WEEK, 90)], MONDAY + 3 * WEEK)
        self.assertEqual(case.values.score, 90)


class Order(unittest.TestCase):
    def test_seriousness_adds_only_the_low_signs(self):
        case = Judged(Signs(True, False, True), Signs(0.60, 1, 20), True)
        self.assertAlmostEqual(seriousness(case), 0.20 + 0.50)

    def test_equal_cases_share_the_last_place(self):
        case = Judged(Signs(False, False, True), Signs(1, 1, 20), True)
        self.assertAlmostEqual(most_serious([case] * 12), 12 * 0.50)


if __name__ == "__main__":
    unittest.main()
