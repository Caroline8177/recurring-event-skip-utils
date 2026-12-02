import unittest

from recurring_event_skip_utils import RecurringRule, count_skipped


class RecurringRuleTests(unittest.TestCase):
    def test_occurrence_positions(self):
        rule = RecurringRule(start=10, period=5, count=4)
        self.assertEqual([rule.occurrence(i) for i in range(4)], [10, 15, 20, 25])

    def test_last_occurrence(self):
        rule = RecurringRule(start=10, period=5, count=4)
        self.assertEqual(rule.last(), 25)

    def test_last_on_empty_rule_raises(self):
        rule = RecurringRule(start=10, period=5, count=0)
        with self.assertRaises(ValueError):
            rule.last()

    def test_occurrence_out_of_range(self):
        rule = RecurringRule(start=10, period=5, count=4)
        with self.assertRaises(IndexError):
            rule.occurrence(4)
        with self.assertRaises(IndexError):
            rule.occurrence(-1)

    def test_invalid_period_rejected(self):
        with self.assertRaises(ValueError):
            RecurringRule(start=0, period=0, count=3)
        with self.assertRaises(ValueError):
            RecurringRule(start=0, period=-2, count=3)

    def test_invalid_count_rejected(self):
        with self.assertRaises(ValueError):
            RecurringRule(start=0, period=1, count=-1)


class CountSkippedTests(unittest.TestCase):
    def setUp(self):
        # Occurrences at 10, 15, 20, 25, 30.
        self.rule = RecurringRule(start=10, period=5, count=5)

    def test_window_covers_whole_rule(self):
        self.assertEqual(count_skipped(self.rule, 0, 100), 5)

    def test_window_covers_exactly_one_occurrence(self):
        self.assertEqual(count_skipped(self.rule, 15, 15), 1)

    def test_window_between_occurrences(self):
        self.assertEqual(count_skipped(self.rule, 16, 19), 0)

    def test_window_endpoints_are_inclusive(self):
        self.assertEqual(count_skipped(self.rule, 15, 20), 2)

    def test_window_clipped_to_rule_start(self):
        # Window starts before the rule; only occurrences from 10 onward count.
        self.assertEqual(count_skipped(self.rule, -100, 15), 2)

    def test_window_clipped_to_rule_end(self):
        # Window extends past the last occurrence at 30.
        self.assertEqual(count_skipped(self.rule, 25, 1000), 2)

    def test_window_entirely_before_rule(self):
        self.assertEqual(count_skipped(self.rule, -50, -1), 0)

    def test_window_entirely_after_rule(self):
        self.assertEqual(count_skipped(self.rule, 31, 99), 0)

    def test_inverted_window_is_empty(self):
        self.assertEqual(count_skipped(self.rule, 20, 15), 0)

    def test_empty_rule_has_nothing_to_skip(self):
        rule = RecurringRule(start=0, period=3, count=0)
        self.assertEqual(count_skipped(rule, -100, 100), 0)

    def test_single_occurrence_rule(self):
        rule = RecurringRule(start=7, period=4, count=1)
        self.assertEqual(count_skipped(rule, 7, 7), 1)
        self.assertEqual(count_skipped(rule, 8, 8), 0)

    def test_negative_start_and_period_units(self):
        # The library is integer-based, so negative timestamps must work the
        # same way as positive ones.
        rule = RecurringRule(start=-10, period=3, count=3)  # -10, -7, -4
        self.assertEqual(count_skipped(rule, -9, -4), 2)
        self.assertEqual(count_skipped(rule, -10, -10), 1)

    def test_large_period_gap(self):
        rule = RecurringRule(start=0, period=1000, count=3)  # 0, 1000, 2000
        self.assertEqual(count_skipped(rule, 1, 999), 0)
        self.assertEqual(count_skipped(rule, 0, 1000), 2)
        self.assertEqual(count_skipped(rule, 1001, 1999), 0)
        self.assertEqual(count_skipped(rule, 1000, 2000), 2)


if __name__ == "__main__":
    unittest.main()
