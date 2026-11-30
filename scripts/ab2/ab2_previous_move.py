"""Experimental internal move-order hints across iterative-deepening depths.

Hints only reorder existing shortlist entries. A value from another search
depth is never used as a score or bound. Root ordering remains Controle's.
"""
from agents import register
from agents.ab2_controle import AB2Controle
from agents.ab_variants import position_key


@register('ab2-previous-move')
class PreviousMoveAB2(AB2Controle):
    def __init__(self, hint_limit=8192, hints_enabled=True, **kwargs):
        super().__init__(**kwargs)
        if type(hint_limit) is not int or not 1 <= hint_limit <= 100000:
            raise ValueError('hint_limit must be an integer in [1, 100000].')
        if type(hints_enabled) is not bool:
            raise ValueError('hints_enabled must be a boolean.')
        self.hint_limit, self.hints_enabled = hint_limit, hints_enabled
        self.previous_moves = {}
        self.hint_matches = self.hint_saved = 0

    def choose_moves(self, node, context):
        self.previous_moves = {}
        self.hint_matches = self.hint_saved = 0
        moves = super().choose_moves(node, context)
        self.info.update(experiment='ab2-previous-move', hint_matches=self.hint_matches,
                         hint_saved=self.hint_saved)
        return moves

    def plans(self, node, principal=None, tactical=False):
        key = position_key(node)
        hint = None
        if self.hints_enabled and key != self.root_key and principal is None:
            entry = self.previous_moves.get(key)
            hint = entry[1] if entry else None
        rows = super().plans(node, principal=principal if principal is not None else hint, tactical=tactical)
        if hint is not None and any(row[1] == hint for row in rows):
            self.hint_matches += 1
        return rows

    def search(self, node, depth, alpha, beta, qleft=0):
        value, move = super().search(node, depth, alpha, beta, qleft)
        if self.hints_enabled and move is not None and depth > 0:
            key = position_key(node)
            old = self.previous_moves.get(key)
            if old is None or depth >= old[0]:
                if old is None and len(self.previous_moves) >= self.hint_limit:
                    self.previous_moves.clear()
                self.previous_moves[key] = (depth, move)
                self.hint_saved += 1
        return value, move
