"""Register the measured AB2 + MCTS candidate for the live client."""
from agents import register
from scripts.ab2.ab2_mcts_hybrid import AB2MCTSProposal


@register('tournament-hybrid')
class TournamentHybrid(AB2MCTSProposal):
    """Use the exact AB2 and MCTS parameters from the 96-game comparison."""

    def __init__(self, **config):
        measured = dict(depth=1, max_depth=24, width=7, extra=0, tt_size=50000,
                        mcts_fraction=.15, mcts_max_seconds=.225)
        measured.update(config)
        super().__init__(**measured)
