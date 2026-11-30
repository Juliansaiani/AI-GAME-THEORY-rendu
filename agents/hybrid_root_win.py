"""Experimental hybrid with a bounded check for an immediate certain win."""
import time

from agents import register
from agents.tournament_hybrid import TournamentHybrid
from scripts.ab2.ab2_forced_win import forced_elimination
from simulator import get_outcome


@register('hybrid-root-win')
class HybridRootWin(TournamentHybrid):
    """Only change the current move when a legal, certain elimination exists."""

    def choose_moves(self, position, context):
        started = time.perf_counter()
        deadline = context.deadline

        def check():
            if deadline is not None and time.perf_counter() >= deadline - .05:
                raise TimeoutError('Root win check exhausted its safety margin')

        winning = None
        try:
            check()
            if get_outcome(position, max_plies=context.max_plies) is None:
                winning = forced_elimination(position, check=check)
                check()
        except TimeoutError:
            winning = None
        if winning:
            self.info = {'experiment': 'hybrid-root-win', 'root_win': True,
                         'root_check_seconds': time.perf_counter() - started,
                         'depth': 0, 'bootstrap': False}
            return winning
        check_seconds = time.perf_counter() - started
        moves = super().choose_moves(position, context)
        self.info.update(experiment='hybrid-root-win', root_win=False,
                         root_check_seconds=check_seconds)
        return moves
