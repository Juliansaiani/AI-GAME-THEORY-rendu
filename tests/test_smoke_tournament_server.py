import unittest
from unittest.mock import MagicMock, call, patch

from scripts.smoke_tournament_server import allocate_port, owns_server_socket


class ServerPortTests(unittest.TestCase):
    def test_skips_busy_ports_without_connecting(self):
        sock = MagicMock()
        sock.__enter__.return_value = sock
        sock.bind.side_effect = [OSError('in use'), None]
        with patch('scripts.smoke_tournament_server.socket.socket', return_value=sock):
            self.assertEqual(allocate_port(), 40001)
        self.assertEqual(sock.bind.call_args_list, [call(('127.0.0.1', 40000)), call(('127.0.0.1', 40001))])
        sock.connect.assert_not_called()

    def test_socket_owner_detection_does_not_depend_on_status_text(self):
        rows = ('  TCP 127.0.0.1:40000 0.0.0.0:0 CLOSED 21744\n'
                '  TCP 127.0.0.1:40001 127.0.0.1:50200 ESTABLISHED 21744\n'
                '  TCP 127.0.0.1:40002 0.0.0.0:0 LISTENING 99\n')
        self.assertTrue(owns_server_socket(rows, 40000, 21744))
        self.assertFalse(owns_server_socket(rows, 40001, 21744))
        self.assertFalse(owns_server_socket(rows, 40002, 21744))
        self.assertFalse(owns_server_socket(rows, 4000, 21744))


if __name__ == '__main__':
    unittest.main()
