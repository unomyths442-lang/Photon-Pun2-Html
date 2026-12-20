import unittest
import threading
from urllib.request import urlopen
from http.server import ThreadingHTTPServer
import server

class RoomBrowserTests(unittest.TestCase):
    def test_health_routes(self):
        httpd = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            for route in ('/health', '/api/health'):
                with urlopen(f'http://127.0.0.1:{httpd.server_port}{route}') as response:
                    self.assertEqual(response.status, 200)
                    self.assertTrue(response.read())
        finally:
            httpd.shutdown()
            httpd.server_close()
            thread.join()

    def test_serializable_photon_keys_and_nested_values(self):
        self.assertEqual(server._serializable({253: {'mp': 2}, 'xs': [1, True]}), {'253': {'mp': 2}, 'xs': [1, True]})
    def test_serializable_unknown_photon_scalar(self):
        class ByteLike:
            def __int__(self): return 7
        self.assertEqual(server._serializable(ByteLike()), 7)
if __name__ == '__main__': unittest.main()
