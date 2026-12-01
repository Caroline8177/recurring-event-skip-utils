"""Recurring event skip counting.

The model here is intentionally narrow.  A recurring rule is described by
three integers: the first occurrence (``start``), the spacing between
occurrences (``period``), and the number of occurrences that were supposed to
happen (``count``).  Occurrence ``i`` (0-based) is scheduled at
``start + i * period``.

A missed window is a closed interval ``[missed_start, missed_end]`` measured in
the same integer units as ``start`` and ``period``.  The calculator returns how
many scheduled occurrences fall inside that window.  This is the definition the
README commits to; the tests assert against it directly.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RecurringRule:
    """A recurring event described by a start, a period, and a count.

    ``start`` is the first occurrence.  ``period`` must be positive; zero or
    negative periods would make the sequence non-progressing and the skip count
    ambiguous, so they are rejected at construction time.  ``count`` is the
    total number of occurrences that the rule ever produces.
    """

    start: int
    period: int
    count: int

    def __post_init__(self) -> None:
        if self.period <= 0:
            raise ValueError("period must be positive")
        if self.count < 0:
            raise ValueError("count must be non-negative")

    def occurrence(self, index: int) -> int:
        """Return the timestamp of the ``index``-th occurrence (0-based)."""
        if index < 0 or index >= self.count:
            raise IndexError("occurrence index out of range")
        return self.start + index * self.period

    def last(self) -> int:
        """Return the timestamp of the final occurrence.

        Raises ``ValueError`` when the rule produces no occurrences, because a
        last occurrence does not exist in that case.
        """
        if self.count == 0:
            raise ValueError("rule has no occurrences")
        return self.start + (self.count - 1) * self.period


def count_skipped(rule: RecurringRule, missed_start: int, missed_end: int) -> int:
    """Count scheduled occurrences that fall inside ``[missed_start, missed_end]``.

    The interval is closed on both ends, matching how a user reads a calendar
    window ("from Monday through Friday" includes both endpoints).  The count is
    clamped to the rule's own range: occurrences before ``rule.start`` or after
    ``rule.last()`` are never counted, even if the window reaches them.

    A window whose end is before its start yields zero rather than an error;
    an inverted window simply contains nothing.
    """
    if missed_end < missed_start:
        return 0
    if rule.count == 0:
        return 0

    first = rule.start
    last = rule.last()

    # Intersect the window with the rule's real span.  Doing this up front
    # keeps the index arithmetic below in terms of a non-empty range.
    lo = max(missed_start, first)
    hi = min(missed_end, last)
    if hi < lo:
        return 0

    # First index whose occurrence is >= lo.  Integer ceiling division avoids
    # floating point entirely, which matters because the whole library is
    # integer-based.
    first_index = max(0, _ceil_div(lo - first, rule.period))
    last_index = min(rule.count - 1, (hi - first) // rule.period)

    if last_index < first_index:
        return 0
    return last_index - first_index + 1


def _ceil_div(numerator: int, denominator: int) -> int:
    """Ceiling division for integers, valid for negative numerators.

    Python's ``//`` floors toward negative infinity, so plain ``-(-a // b)``
    is used here to get the mathematical ceiling without branching.
    """
    return -((-numerator) // denominator)
