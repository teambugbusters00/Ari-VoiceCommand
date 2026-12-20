import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import ari_preview as ari
from ari_profile import ProfileStore
from ari_providers import GOOGLE, detect_provider, gemini_request, model_catalog, provider_error


class Connections(unittest.TestCase):
    def test_key_detection_is_conservative(self):
        for key, provider in [("AIzaabc", GOOGLE), ("gsk_abc", "Groq"),
                              ("sk-or-v1-abc", "OpenRouter"), ("sk-proj-abc", "OpenAI"),
                              ("key-without-prefix", None)]:
            self.assertEqual(detect_provider(key), provider)

    def test_gemini_lists_live_models_and_handles_pagination(self):
        calls = []
        def network(url, body, headers, maximum):
            calls.append(url)
            self.assertEqual(headers, {"x-goog-api-key": "AIza-not-real"})
            self.assertNotIn("AIza", url)
            self.assertIsNone(body)
            if len(calls) == 1:
                payload = {"models": [{"name": "models/gemini-new", "supportedGenerationMethods": ["generateContent"]},
                                      {"name": "models/embedding", "supportedGenerationMethods": ["embedContent"]}],
                           "nextPageToken": "next+h"}
            else:
                payload = {"models": [{"name": "models/gemma-new", "supportedGenerationMethods": ["generateContent"]}]}
            return json.dumps(payload)
        self.assertEqual(model_catalog(GOOGLE, "", "AIza-not-real", network), ("gemini-new", "gemma-new"))
        self.assertTrue(calls[1].endswith("pageToken=next%2Bh"))

    def test_gemini_text_and_photo_are_direct(self):
        session = ari.Session("English", GOOGLE, "models/gemini-new", "AIza-not-real")
        with patch.object(ari, "read_response", return_value=b'{"candidates":[{"content":{"parts":[{"text":"A red car."}]}}]}') as request:
            self.assertEqual(ari.chat(session, [{"role": "user", "content": "Hello"}]), "A red car.")
            self.assertEqual(ari.describe_photo(session, ("image/jpeg", b"image"), ""), "A red car.")
            url, body, headers, _ = request.call_args.args
            self.assertEqual(url, "https://generativelanguage.googleapis.com/v1beta/models/gemini-new:generateContent")
            self.assertEqual(headers, {"x-goog-api-key":"AIza-not-real"})
            self.assertEqual(body["contents"][0]["parts"][1]["inlineData"]["mimeType"], "image/jpeg")
        relay = ari.Session("English", GOOGLE, "gemini-new", "key", relay="https://example.onrender.com")
        with patch.object(ari, "read_response") as request, self.assertRaises(ValueError):
            ari.describe_photo(relay, ("image/jpeg", b"image"), "")
        request.assert_not_called()
        with self.assertRaises(ValueError):
            gemini_request("projects/another/models/gemini", "key", "English", [])

    def test_key_error_does_not_expose_provider_body(self):
        body = b'{"error":{"message":"SECRET KEY","details":[{"reason":"API_KEY_EXPIRED"}]}}'
        error = HTTPError("https://example.invalid", 400, "", None, io.BytesIO(body))
        note = provider_error(error)
        self.assertIn("expired", note)
        self.assertNotIn("SECRET", note)
        self.assertIn("quota", provider_error(HTTPError("https://example.invalid", 429, "", None, None)))

    def test_sprite_is_complete(self):
        for path in ari.character_paths():
            data = path.read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(int.from_bytes(data[16:20], "big"), 200)
        self.assertEqual(len(ari.character_paths()), 10)

    @unittest.skipUnless(os.name == "nt", "actual DPAPI roundtrip requires Windows")
    def test_windows_profile_encrypts_and_forgets(self):
        with tempfile.TemporaryDirectory() as directory:
            store = ProfileStore(Path(directory) / "profile.dpapi")
            value = {"provider": GOOGLE, "language": "English", "model": "gemini-new", "key": "AIza-not-real"}
            store.save(value)
            self.assertNotIn(value["key"].encode(), store.path.read_bytes())
            self.assertEqual(store.load(), value)
            store.forget()
            self.assertIsNone(store.load())
