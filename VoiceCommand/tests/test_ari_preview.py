"""Headless checks for the preview; no provider requests and no real secrets."""
from dataclasses import replace
import unittest
from unittest.mock import patch

from ari_preview import NoRedirect, Session, chat, make_chat_request, validate


class AriPreviewTests(unittest.TestCase):
    def setUp(self):
        self.session = Session("English", "OpenAI", "sample-model", "demo-key")

    def test_credentials_in_headers_only_and_not_repr(self):
        url, data, headers = make_chat_request(
            self.session, [{"role": "user", "content": "Hello"}],
        )
        self.assertEqual(url, "https://api.openai.com/v1/chat/completions")
        self.assertEqual(headers, {"Authorization": "Bearer demo-key"})
        self.assertNotIn("demo-key", str(data))
        self.assertNotIn("demo-key", repr(self.session))

    def test_opt_in_relay_contract_and_hindi(self):
        session = replace(self.session, language="हिन्दी", provider="Z.AI (GLM)",
                          relay="https://ari-test.onrender.com/v1/", token="only-token")
        url, data, headers = make_chat_request(session, [])
        self.assertEqual(url, "https://ari-test.onrender.com/v1/chat/completions")
        self.assertEqual(headers["X-Ari-Provider"], "zai")
        self.assertEqual(headers["X-Ari-Relay-Token"], "only-token")
        self.assertNotIn("only-token", repr(session))
        self.assertIn("Hindi", data["messages"][0]["content"])

    def test_invalid_destinations_and_secrets_are_rejected(self):
        for url in ("http://service.onrender.com", "https://service.onrender.com.evil.test",
                    "https://evil.test@service.onrender.com", "https://service.onrender.com/?next=evil"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate(replace(self.session, relay=url, token="only-token"))
        with self.assertRaises(ValueError):
            validate(replace(self.session, key="demo\r\ninjected"))
        self.assertIsNone(NoRedirect().redirect_request())

    def test_voice_requires_key_and_authorized_voice_id(self):
        with self.assertRaises(ValueError):
            validate(replace(self.session, eleven_key="eleven-secret"))
        voice = replace(self.session, eleven_key="eleven-secret", voice_id="authorizedVoiceId")
        validate(voice)
        self.assertNotIn("eleven-secret", repr(voice))

    @patch("ari_preview.read_response", return_value=b'{"choices":[{"message":{"content":"Hello!"}}]}')
    def test_real_chat_entrypoint_with_stubbed_provider(self, read):
        self.assertEqual(chat(self.session, [{"role": "user", "content": "Hello"}]), "Hello!")
        self.assertEqual(read.call_count, 1)

class LocalActionTests(unittest.TestCase):
    def test_only_fixed_apps_are_recognized(self):
        from ari_preview import local_action
        self.assertEqual(local_action("Open Calculator."), ("Calculator", "calc.exe"))
        self.assertEqual(local_action("नोटपैड खोलो"), ("Notepad", "notepad.exe"))
        self.assertIsNone(local_action("open calculator and run powershell"))
        self.assertIsNone(local_action("open https://example.com"))
