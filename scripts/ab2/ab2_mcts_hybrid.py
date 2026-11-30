"""AB2 Controle plus one MCTS V6 root proposal under one shared deadline.

MCTS gets a bounded fraction of the available CPU time. AB2 then searches its
normal candidates plus the legal, non-fallback MCTS proposal (if different).
AB2's own exact chance handling, terminal rules and choice remain authoritative.
"""
import math
import time

from agents import TurnContext, register
from agents.ab2_controle import AB2Controle
from agents.ab_variants import position_key, signature
from candidates import supported_turn
from scripts.mcts_v6 import EndgameMCTSAgent
from simulator import simulate_turn


@register('ab2-mcts-proposal')
class AB2MCTSProposal(AB2Controle):
    def __init__(self, mcts_fraction=.15, mcts_max_seconds=.225, **kwargs):
        super().__init__(**kwargs)
        for name, value, upper in (('mcts_fraction', mcts_fraction, .5),
                                   ('mcts_max_seconds', mcts_max_seconds, 1.0)):
            if (isinstance(value, bool) or not isinstance(value, (int, float)) or
                    not math.isfinite(value) or not 0 <= value <= upper):
                raise ValueError(f'{name} must be finite and between 0 and {upper}.')
        self.mcts_fraction, self.mcts_max_seconds = mcts_fraction, mcts_max_seconds
        self.proposer = EndgameMCTSAgent(iterations=100000)
        self.proposal = None
        self.proposal_seen = self.proposal_added = 0
        self.proposal_iterations = self.proposal_fallback = 0
        self.proposal_attempted = False
        self.proposal_seconds = 0.0

    def new_game(self, position, species, seed):
        super().new_game(position, species, seed)
        self.proposer.new_game(position, species, seed ^ 0x4D435453)

    def choose_moves(self, position, context):
        self.proposal = None
        self.proposal_seen = self.proposal_added = 0
        self.proposal_iterations = self.proposal_fallback = 0
        self.proposal_attempted = False
        self.proposal_seconds = 0.0
        now = time.perf_counter()
        remaining = float('inf') if context.deadline is None else max(0.0, context.deadline-now)
        budget = min(self.mcts_max_seconds, self.mcts_fraction * remaining if math.isfinite(remaining)
                     else self.mcts_max_seconds, max(0.0, remaining-.05))
        if self.mcts_fraction and budget >= .005:
            self.proposal_attempted = True
            started = time.perf_counter()
            proposed = self.proposer.choose_moves(
                position, TurnContext(started+budget, context.max_plies, context.history))
            self.proposal_seconds = time.perf_counter()-started
            info = self.proposer.info or {}
            self.proposal_iterations = info.get('iterations', 0)
            self.proposal_fallback = bool(info.get('fallback', True))
            if not self.proposal_fallback and supported_turn(position.to_game_state(), proposed):
                self.proposal = signature(proposed)
        chosen = super().choose_moves(position, context)
        self.info.update(experiment='ab2-mcts-proposal', mcts_iterations=self.proposal_iterations,
                         mcts_attempted=self.proposal_attempted, mcts_fallback=self.proposal_fallback,
                         mcts_seconds=self.proposal_seconds,
                         proposal_seen=self.proposal_seen, proposal_added=self.proposal_added,
                         proposal_chosen=bool(self.proposal and signature(chosen) == self.proposal))
        return chosen

    def _plans(self, node):
        rows = super()._plans(node)
        if self.proposal is None or position_key(node) != self.root_key:
            return rows
        self.check()
        self.proposal_seen = 1
        if any(row[1] == self.proposal for row in rows):
            return rows
        # The proposal is an extra root option. None of Controle's own choices
        # is evicted. Internal nodes still use the original width and policy.
        if not supported_turn(node.to_game_state(), self.proposal):
            return rows
        child = simulate_turn(node, self.proposal, None)
        score = -self.leaf(child)
        self.proposal_added = 1
        return [*rows, (score, self.proposal, child)]
