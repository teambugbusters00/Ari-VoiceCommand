import unittest

from fastapi.testclient import TestClient
from ari_relay import app


class LandingTests(unittest.TestCase):
    def test_frontend_describes_local_only_screenshot_and_links_to_preview(self):
        response = TestClient(app).get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn("frame-ancestors 'none'", response.headers["content-security-policy"])
        self.assertIn("screenshot does not go to Render", response.text)
        self.assertIn("/actions/workflows/ari-ota.yml", response.text)
        self.assertNotIn("ARI_OTA_GITHUB_READ_TOKEN", response.text)
