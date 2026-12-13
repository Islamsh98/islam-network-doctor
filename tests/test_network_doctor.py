import socket
import unittest
from unittest.mock import patch
import network_doctor as nd


class Tests(unittest.TestCase):
    def test_host(self):
        for value in ['example.com', '192.168.1.1', '::1', 'localhost']:
            self.assertEqual(nd.validate_host(value), value)

    def test_reject_options(self):
        for value in ['-n', 'foo;bar', 'https://example.com', '', 'a b']:
            with self.assertRaises(ValueError):
                nd.validate_host(value)

    def test_local_dns(self):
        self.assertTrue(nd.resolve('127.0.0.1')['ok'])

    def test_tcp_local(self):
        with socket.socket() as listener:
            listener.bind(('127.0.0.1', 0))
            listener.listen()
            self.assertTrue(nd.tcp_check('127.0.0.1', listener.getsockname()[1])['ok'])

    @patch('network_doctor.shutil.which', return_value=None)
    def test_missing_command(self, _mock):
        self.assertFalse(nd.run_command(['ping'])['ok'])

    @patch('network_doctor.tcp_check', return_value={'ok': True})
    @patch('network_doctor.ping', return_value={'ok': True})
    def test_report(self, _ping, _tcp):
        result = nd.diagnose('127.0.0.1')
        self.assertEqual(result['version'], '0.1.0')
        self.assertNotIn('trace', result)


if __name__ == '__main__':
    unittest.main()
