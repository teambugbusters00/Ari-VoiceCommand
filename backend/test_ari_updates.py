import hashlib
from unittest import TestCase
from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient
from ari_relay import app
from ari_updates import choose_release, safe_storage_location


class UpdateTests(TestCase):
    def test_release_selects_only_designated_tag_and_binary(self):
        def row(version, **overrides):
            return {"tag_name": version, "draft": False, "prerelease": False,
                    "assets": [{"id": 7, "name": "Ari-Preview.exe", "state": "uploaded",
                                "size": 1024, "digest": "sha256:" + "a"*64}], **overrides}
        rows = [row("ari-ota-v0.9.0"), row("ari-ota-v0.10.0"),
                row("ari-ota-v8.0.0", draft=True), row("v9.0.0")]
        self.assertEqual(choose_release(rows)[1], "0.10.0")
        self.assertEqual(choose_release(rows, "0.9.0")[1], "0.9.0")
        self.assertIsNone(choose_release([row("ari-ota-v2.0.0", assets=[{"name":"source.zip"}])]))

    def test_download_never_redirects_to_arbitrary_hosts(self):
        self.assertTrue(safe_storage_location("https://release-assets.githubusercontent.com/path?temp=example"))
        for host in ("https://release-assets.githubusercontent.com.evil.test/path",
                     "https://release-assets.githubusercontent.com@evil.test/path",
                     "http://release-assets.githubusercontent.com/path"):
            self.assertFalse(safe_storage_location(host))

    @patch("ari_updates.release_record", new_callable=AsyncMock)
    def test_manifest_never_exposes_private_github_asset_url_or_token(self, release_record):
        release_record.return_value = ((1, 2, 3), "1.2.3", 100, "a" * 64, 50)
        response = TestClient(app).get("/v1/updates/windows")
        self.assertEqual(response.json(), {"version":"1.2.3", "sha256": "a" * 64, "bytes":100,
                                          "download":"/download?version=1.2.3"})
        self.assertEqual(TestClient(app).get("/download?version=abc").status_code, 400)

    def test_missing_token_fails_closed(self):
        with patch.dict("os.environ", {"ARI_OTA_GITHUB_READ_TOKEN": ""}):
            self.assertEqual(TestClient(app).get("/download").status_code, 503)

    @patch("ari_updates.release_record", new_callable=AsyncMock)
    def test_direct_github_binary_must_match_release_digest(self, release_record):
        expected = b"MZ sample"
        release_record.return_value = ((1, 2, 3), "1.2.3", len(expected), hashlib.sha256(expected).hexdigest(), 50)
        factory = httpx.AsyncClient
        for binary in (expected, b"MZ forged", b"MZ sample!"):
            with self.subTest(binary=binary):
                def reply(request):
                    self.assertEqual(request.url.host, "api.github.com")
                    self.assertTrue(request.url.path.endswith("/releases/assets/50"))
                    return httpx.Response(200, content=binary, headers={"Content-Type": "application/octet-stream"})

                with patch("ari_updates.httpx.AsyncClient", side_effect=lambda **kw: factory(
                        transport=httpx.MockTransport(reply), **kw)), patch.dict(
                        "os.environ", {"ARI_OTA_GITHUB_READ_TOKEN": "a" * 32}):
                    response = TestClient(app).get("/download")
                self.assertEqual(response.status_code, 200 if binary == expected else 503)
                if binary == expected:
                    self.assertEqual(response.content, expected)
