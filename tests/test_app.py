import json
import os
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

from app import Handler


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path):
        return urlopen(self.base_url + path, timeout=5)

    def test_home(self):
        with patch.dict(os.environ, {"APP_VERSION": "1.2.3"}):
            with self.get("/") as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.headers.get_content_type(), "application/json")
                body = response.read()
                self.assertEqual(int(response.headers["Content-Length"]), len(body))
                self.assertEqual(json.loads(body), {"message": "Hello from CI/CD!", "version": "1.2.3"})

    def test_default_version(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.get("/") as response:
                self.assertEqual(json.load(response)["version"], "dev")

    def test_health(self):
        with self.get("/health") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response), {"status": "ok"})

    def test_health_with_query(self):
        with self.get("/health?probe=1") as response:
            self.assertEqual(json.load(response), {"status": "ok"})

    def test_missing_route(self):
        with self.assertRaises(HTTPError) as raised:
            self.get("/missing")
        with raised.exception as response:
            self.assertEqual(response.code, 404)
            self.assertEqual(json.load(response), {"error": "Not found"})


if __name__ == "__main__":
    unittest.main()
