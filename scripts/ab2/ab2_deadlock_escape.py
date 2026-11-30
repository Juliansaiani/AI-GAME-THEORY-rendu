"""Experimental cautious root-only repetition adjustment while behind.

Only deterministic, quiet root moves that recreate a previously observed
after-move board are adjusted. A monotone piecewise-linear transform preserves
exact win, draw and loss scores; inverse windows preserve alpha-beta bounds.
This is a hypothesis, not proof that repeating is strategically wrong.
"""
from collections import Counter
import math
import time

from agents import register
from agents.ab2_controle import AB2Controle
from agents.ab2_experiments import repetition_key
from agents.ab_variants import SCORE, position_key
from game import Cell
from simulator import get_outcome, opponent, simulate_turn


def adjust(value, weight):
    """Discount interior values; preserve -SCORE, 0 and SCORE exactly."""
    if value <= -SCORE or value >= SCORE or value == 0:
        return value
    half = SCORE / 2
    if value < -half:
        return (1-weight) * value - weight * SCORE
    if value < 0:
        return (1+weight) * value
    if value <= half:
        return (1-weight) * value
    return (1+weight) * value - weight * SCORE


def inverse_adjust(value, weight):
    if value <= -SCORE or value >= SCORE or value == 0:
        return value
    if value < -(1+weight)*SCORE/2:
        return (value + weight*SCORE) / (1-weight)
    if value < 0:
        return value / (1+weight)
    if value <= (1-weight)*SCORE/2:
        return value / (1-weight)
    return (value + weight*SCORE) / (1+weight)


@register('ab2-deadlock-escape')
class DeadlockEscapeAB2(AB2Controle):
    def __init__(self, repeat_weight=.01, history_limit=24, **kwargs):
        super().__init__(**kwargs)
        if (isinstance(repeat_weight, bool) or not isinstance(repeat_weight, (int, float)) or
                not math.isfinite(repeat_weight) or not 0 <= repeat_weight <= .05):
            raise ValueError('repeat_weight must be finite and between 0 and 0.05.')
        if type(history_limit) is not int or not 1 <= history_limit <= 100:
            raise ValueError('history_limit must be an integer from 1 through 100.')
        self.repeat_weight, self.history_limit = repeat_weight, history_limit
        self.escape_history = Counter()
        self.escape_behind = False
        self.escape_adjustments = 0

    def choose_moves(self, node, context):
        self.escape_history = Counter()
        self.escape_adjustments = 0
        actor, enemy = node.to_play, opponent(node.to_play)
        self.escape_behind = (sum(getattr(c, actor) for c in node.cells.values()) <
                              sum(getattr(c, enemy) for c in node.cells.values()))
        if self.repeat_weight and self.escape_behind:
            for prior, moves in context.history[-self.history_limit:]:
                if context.deadline is not None and time.perf_counter() >= context.deadline:
                    break
                if not moves:
                    continue
                other = opponent(prior.to_play)
                cells = [prior.cells.get((m[3], m[4]), Cell()) for m in moves]
                if any(c.humans or getattr(c, other) for c in cells):
                    continue
                after = simulate_turn(prior, moves, None)
                self.escape_history[repetition_key(after)] += 1
        result = super().choose_moves(node, context)
        self.info.update(experiment='ab2-deadlock-escape', escape_behind=self.escape_behind,
                         escape_adjustments=self.escape_adjustments,
                         escape_history_boards=len(self.escape_history), repeat_weight=self.repeat_weight)
        return result

    def action_value(self, node, moves, child, depth, alpha, beta, qleft):
        if not self.repeat_weight or not self.escape_behind or position_key(node) != self.root_key:
            return super().action_value(node, moves, child, depth, alpha, beta, qleft)
        enemy = opponent(node.to_play)
        if any((cell := node.cells.get((m[3], m[4]), Cell())).humans or getattr(cell, enemy)
               for m in moves):
            return super().action_value(node, moves, child, depth, alpha, beta, qleft)
        if (get_outcome(child, max_plies=self.max_plies) is not None or
                not self.escape_history[repetition_key(child)]):
            return super().action_value(node, moves, child, depth, alpha, beta, qleft)
        self.check()
        self.escape_adjustments += 1
        w = self.repeat_weight
        value = super().action_value(node, moves, child, depth,
                                     inverse_adjust(alpha, w), inverse_adjust(beta, w), qleft)
        return adjust(value, w)
