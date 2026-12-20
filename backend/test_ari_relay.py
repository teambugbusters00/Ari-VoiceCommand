from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from ari_relay import app


class PublicBoundaryTests(TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_only_metadata_available_without_credentials(self):
        for path in ("/ari_relay.py", "/source", "/docs", "/openapi.json", "/.git/config"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json(), {"detail": "Not Found"})
                self.assertEqual(response.headers["cache-control"], "no-store")
        with patch.dict("os.environ", {"ARI_RELAY_TOKEN": "x" * 40}):
            response = self.client.post("/v1/chat/completions", json={})
            self.assertEqual(response.status_code, 401)
            self.assertNotIn("xxxxxxxx", response.text)
        self.assertEqual(self.client.get("/healthz").json()["status"], "ok")

    def test_unexpected_error_does_not_return_source(self):
        @app.get("/_test_error")
        async def test_route():
            raise RuntimeError("sensitive source location and secret")
        try:
            response = self.client.get("/_test_error")
            self.assertEqual(response.status_code, 500)
            self.assertEqual(response.json(), {"detail": "Internal server error"})
        finally:
            app.router.routes[:] = [r for r in app.router.routes if getattr(r, "path", "") != "/_test_error"]
