import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch
from ari_update import ReleaseRedirect, download_update, validate
from urllib.request import Request


class UpdateClientTests(TestCase):
    def data(self, contents):
        return {"version":"1.2.3", "sha256":hashlib.sha256(contents).hexdigest(),
                "bytes":len(contents), "download":"/download?version=1.2.3"}

    def test_metadata_and_redirect_only_accept_fixed_origins(self):
        bad = {**self.data(b"test"), "download":"https://elsewhere.test/payload.exe"}
        with self.assertRaises(ValueError):
            validate(bad)
        redir = ReleaseRedirect()
        self.assertIsNone(redir.redirect_request(Request("https://ari-voicecommand.onrender.com/download"),
                None, 302, "", {}, "https://elsewhere.test/file"))

    @patch("ari_update.updater")
    def test_verified_file_is_saved_but_tampered_file_is_not(self, opener):
        with TemporaryDirectory() as directory:
            target = Path(directory) / "Ari.exe"
            fake = MagicMock()
            fake.open.side_effect = [io.BytesIO(b"right"), io.BytesIO(b"wrong")]
            opener.return_value = fake
            self.assertEqual(download_update(self.data(b"right"), target), str(target))
            with self.assertRaises(ValueError):
                download_update(self.data(b"right"), target)
            self.assertEqual(target.read_bytes(), b"right")
            self.assertEqual(list(Path(directory).iterdir()), [target])
