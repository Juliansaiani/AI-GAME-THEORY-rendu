"""Experimental AB2 Controle with sampled uncertain root battle outcomes.

Controle already evaluates the complete distribution at uncertain battles.
This ablation replaces that exact calculation ONLY at the root with a fixed
number of sampled outcomes, seeking more search for the same CPU budget. All
other nodes retain Controle's exact chance logic. It is an approximation, not
an exact chance bound or a proven improvement.
"""

from hashlib import sha256
import random

from agents import register
from agents.ab2_controle import AB2Controle
from agents.ab2_risk import uncertain_combat
from agents.ab_variants import SCORE, position_key, signature
from simulator import simulate_turn


@register("ab2-root-sampled")
class RootSampledAB2(AB2Controle):
    def __init__(self, samples=8, **config):
        if type(samples) is not int or not 0 <= samples <= 64:
            raise ValueError("samples must be an integer from 0 through 64")
        super().__init__(**config)
        self.samples = samples
        self.sample_seed = 0
        self.sampled_calls = 0
        self.sampled_outcomes = 0

    def new_game(self, position, species, seed):
        super().new_game(position, species, seed)
        self.sample_seed = seed

    def action_value(self, node, moves, child, depth, alpha, beta, qleft):
        # Leave normal Controle fully intact away from the root and for
        # deterministic transitions. Samples=0 is an exact parity control.
        if (not self.samples or position_key(node) != self.root_key
                or not uncertain_combat(node, moves)):
            return super().action_value(node, moves, child, depth, alpha, beta, qleft)
        self.check()
        key = repr((self.sample_seed, position_key(node), signature(moves))).encode("utf-8")
        rng = random.Random(int.from_bytes(sha256(key).digest(), "big"))
        self.sampled_calls += 1
        total = 0.0
        for _ in range(self.samples):
            self.check()
            successor = simulate_turn(node, moves, rng)
            self.check()
            # A full child window avoids interpreting sampled averages as
            # deterministic chance-node bounds. An interrupted iteration is
            # discarded by Controle's existing iterative-deepening wrapper.
            score, _ = self.search(successor, depth - 1, -SCORE - 1, SCORE + 1, qleft)
            total -= score
            self.sampled_outcomes += 1
        return total / self.samples

    def choose_moves(self, position, context):
        self.sampled_calls = 0
        self.sampled_outcomes = 0
        moves = super().choose_moves(position, context)
        self.info.update(experiment="ab2-root-sampled", root_samples=self.samples,
                         sampled_calls=self.sampled_calls,
                         sampled_outcomes=self.sampled_outcomes)
        return moves
