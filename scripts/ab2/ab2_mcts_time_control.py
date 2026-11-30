"""Experimental time-only AB2 control for the MCTS proposal hybrid."""
import math
import time

from agents import register
from agents.ab2_controle import AB2Controle


@register('ab2-time-only-control')
class TimeOnlyAB2(AB2Controle):
    """Wait before AB2, approximating the hybrid's fixed MCTS time allocation.

    This isolates a time-budget change, not the effects of MCTS CPU use,
    memory behavior, or exact per-decision runtimes.
    """
    def __init__(self, mcts_fraction=.15, mcts_max_seconds=.225, **kwargs):
        super().__init__(**kwargs)
        for name, value, upper in (('mcts_fraction', mcts_fraction, .5),
                                   ('mcts_max_seconds', mcts_max_seconds, 1.0)):
            if (isinstance(value, bool) or not isinstance(value, (int, float)) or
                    not math.isfinite(value) or not 0 <= value <= upper):
                raise ValueError(f'{name} must be finite and between 0 and {upper}.')
        self.mcts_fraction = mcts_fraction
        self.mcts_max_seconds = mcts_max_seconds

    def choose_moves(self, position, context):
        started = time.perf_counter()
        remaining = float('inf') if context.deadline is None else max(0., context.deadline-started)
        budget = min(self.mcts_max_seconds, self.mcts_fraction * remaining if math.isfinite(remaining)
                     else self.mcts_max_seconds, max(0., remaining-.05))
        if self.mcts_fraction and budget >= .005:
            time.sleep(budget)
        else:
            budget = 0.
        actual_wait = time.perf_counter() - started
        moves = super().choose_moves(position, context)
        self.info.update(experiment='ab2-time-only-control', planned_wait=budget, actual_wait=actual_wait)
        return moves
