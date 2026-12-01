"""Public API for recurring_event_skip_utils.

This package deliberately keeps the surface small: one rule parser, one
calculator.  Everything else lives in :mod:`recurring_event_skip_utils.core`.
"""

from .core import RecurringRule, count_skipped

__all__ = ["RecurringRule", "count_skipped"]
