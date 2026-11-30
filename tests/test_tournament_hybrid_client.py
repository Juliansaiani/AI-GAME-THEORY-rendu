"""Check the measured agent configuration and the live TCP entry point."""
import socket
import subprocess
import sys
import threading
import unittest

from agents import make_agent
from scripts.ab2.ab2_mcts_hybrid import AB2MCTSProposal
from tests.test_bot import ROOT, board, packet, receive_exactly


class TournamentHybridClientTests(unittest.TestCase):
    def test_default_configuration_matches_measured_hybrid(self):
        agent = make_agent('tournament-hybrid')
        self.assertIsInstance(agent, AB2MCTSProposal)
        self.assertEqual((agent.depth, agent.max_depth, agent.width, agent.extra, agent.tt_size),
                         (1, 24, 7, 0, 50000))
        self.assertEqual((agent.mcts_fraction, agent.mcts_max_seconds), (.15, .225))
        self.assertEqual(agent.proposer.config.iterations, 100000)
        reference = make_agent('ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,'
                               'mcts_fraction=0.15,mcts_max_seconds=0.225')
        self.assertEqual(agent.proposer.config, reference.proposer.config)
        self.assertEqual(agent.features, reference.features)
        self.assertIs(type(agent).choose_moves, AB2MCTSProposal.choose_moves)
        fallback = make_agent('ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000')
        self.assertEqual((fallback.depth, fallback.max_depth, fallback.width, fallback.extra, fallback.tt_size),
                         (1, 24, 7, 0, 50000))

    def test_tournament_entry_two_games_on_one_connection(self):
        errors = []
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(('127.0.0.1', 0))
            listener.listen(1)
            listener.settimeout(5)
            port = listener.getsockname()[1]

            def serve():
                try:
                    connection, _ = listener.accept()
                    with connection:
                        connection.settimeout(4)
                        self.assertEqual(receive_exactly(connection, 3), b'NME')
                        n = receive_exactly(connection, 1)[0]
                        self.assertEqual(receive_exactly(connection, n), b'HybridTest')
                        for species in ('vampires', 'werewolves'):
                            records = [(0, 0, 0, 6, 0), (2, 2, 0, 0, 4), (1, 2, 2, 0, 0)]
                            if species == 'werewolves':
                                records = [(x, y, h, w, v) for x, y, h, v, w in records]
                            state = board(records, rows=3, columns=3, home=(0, 0))
                            connection.sendall(b'SET\x03\x03' + packet(b'HUM', [(1, 2)]) + b'HME\x00\x00'
                                               + packet(b'MAP', records) + packet(b'UPD', []))
                            self.assertEqual(receive_exactly(connection, 3), b'MOV')
                            count = receive_exactly(connection, 1)[0]
                            payload = receive_exactly(connection, count * 5)
                            moves = [tuple(payload[i:i+5]) for i in range(0, len(payload), 5)]
                            state.validate_moves(moves)
                            connection.sendall(b'END')
                        connection.sendall(b'BYE')
                except Exception as exc:
                    errors.append(exc)

            worker = threading.Thread(target=serve, daemon=True)
            worker.start()
            result = subprocess.run([sys.executable, '-B', 'tournament_bot.py', '--name', 'HybridTest',
                                     '--move-time', '.2', '127.0.0.1', str(port)],
                                    cwd=ROOT, capture_output=True, text=True, timeout=12)
            worker.join(timeout=5)
            self.assertFalse(worker.is_alive())
            if errors:
                raise errors[0]
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Agent: tournament-hybrid', result.stderr)
        self.assertIn('playing vampires', result.stderr)
        self.assertIn('playing werewolves', result.stderr)
        self.assertIn('Server finished the session.', result.stderr)
        self.assertNotIn('Agent fault', result.stderr)
        self.assertNotIn('Agent new_game failed', result.stderr)


if __name__ == '__main__':
    unittest.main()
