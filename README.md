# recurring-event-skip-utils

Given a recurring rule and a missed window, count how many scheduled
occurrences fall inside that window.

```python
from recurring_event_skip_utils import RecurringRule, count_skipped

# Every 5 units, starting at 10, five occurrences: 10, 15, 20, 25, 30.
rule = RecurringRule(start=10, period=5, count=5)

# The window [15, 20] covers the occurrences at 15 and 20.
assert count_skipped(rule, 15, 20) == 2
```

## Why this exists

When a recurring job is paused, the usual question is not "what is the next
run?" but "how many runs did we miss?".  Answering that by iterating the
sequence is fine for small rules and painful for long ones.  This library does
it with integer arithmetic in constant time.

The trade-off is that the rule is deliberately small: a start, a positive
period, and a count.  There are no calendars, no time zones, and no wall-clock
time anywhere.  If your recurrence is "the second Tuesday of every month",
precompute the timestamps and feed those integers in.  Keeping the unit opaque
is what makes the arithmetic exact and the tests deterministic.

## What counts as skipped

The window is a closed interval `[missed_start, missed_end]`, inclusive on both
ends.  Occurrences outside the rule's own span are never counted, so a window
that starts before `rule.start` is clipped to the first occurrence.  An inverted
window (`missed_end < missed_start`) contains nothing and returns `0` rather
than raising.

## API

- `RecurringRule(start, period, count)` -- frozen dataclass.  `period` must be
  positive and `count` non-negative.  `rule.occurrence(i)` returns the
  `i`-th (0-based) timestamp; `rule.last()` returns the final one and raises
  `ValueError` when `count == 0`.
- `count_skipped(rule, missed_start, missed_end)` -- number of occurrences in
  the closed window, clipped to the rule's span.
