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

    def test_chrome_recognized_only_as_fixed_local_launch(self):
        from ari_preview import local_action
        self.assertEqual(local_action("Chrome खोल दे!"), ("Chrome", "chrome.exe"))
        self.assertIsNone(local_action("open chrome at example.com"))
        self.assertIsNone(local_action("open chrome --headless"))

    def test_queue_is_fifo_bounded_and_clearable(self):
        from ari_preview import RequestQueue
        q = RequestQueue(maximum=2)
        self.assertTrue(q.add("first"))
        self.assertTrue(q.add("second"))
        self.assertFalse(q.add("third"))
        self.assertEqual(q.next(), "first")
        q.clear()
        self.assertIsNone(q.next())

    @patch("ari_preview.read_response", return_value=b'{"output":[{"type":"message","content":[{"type":"output_text","text":"Hi"}]}]}')
    def test_grok_uses_direct_responses_without_retention(self, read):
        s = Session("English", "xAI (Grok)", "grok-4.6", "demo-key")
        self.assertEqual(chat(s, [{"role":"user","content":"Hello"}]), "Hi")
        self.assertEqual(read.call_args.args[0],"https://api.x.ai/v1/responses")
        self.assertEqual(read.call_args.args[1]["store"], False)
        with self.assertRaises(ValueError):
            make_chat_request(replace(s, relay="https://ari.onrender.com", token="demo-token"), [])

    def test_browser_commands_are_explicit_and_keep_query_as_data(self):
        from ari_preview import browser_action
        self.assertEqual(browser_action("Ari, open YouTube".replace(",", "")),
                         ("youtube", "https://www.youtube.com/", False))
        self.assertEqual(browser_action("go to Chrome and open YouTube"),
                         ("youtube", "https://www.youtube.com/", True))
        self.assertEqual(browser_action("Google पर हिंदी कविता खोजो")[0], "google")
        self.assertEqual(browser_action("search YouTube for a&b"),
                         ("youtube", "https://www.youtube.com/results?search_query=a%26b", False))
        self.assertIsNone(browser_action("open file:///C:/Windows"))
        self.assertIsNone(browser_action("open YouTube and run a command"))


class OfflineAndActivityTests(unittest.TestCase):
    def test_offline_cannot_make_cloud_request(self):
        with self.assertRaisesRegex(ValueError, "offline"):
            make_chat_request(Session("English", "OpenAI", "sample", "key", offline=True), [])

    def test_local_activity_isolated_by_profile_day_and_deletable(self):
        from ari_preview import ActivityJournal
        from datetime import datetime
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as base:
            a = ActivityJournal(Path(base) / "user-a" / "activity.sqlite3")
            b = ActivityJournal(Path(base) / "user-b" / "activity.sqlite3")
            now = datetime(2026, 12, 20, 18)
            self.assertEqual(a.today(now), [])
            self.assertFalse(a.path.exists())
            a.record("Calculator", True, now)
            a.record("Chrome", False, now.replace(day=19))
            with self.assertRaises(ValueError):
                a.record("secret prompt or URL", True, now)
            self.assertEqual(a.today(now), [("18:00:00", "Calculator", 1)])
            self.assertEqual(b.today(now), [])
            a.clear()
            self.assertEqual(a.today(now), [])
            self.assertEqual(a.today(now.replace(day=19)), [])

    def test_trained_offline_hints_are_not_executable_commands(self):
        from ari_intent import evaluate, load_model, offline_hint
        from ari_preview import local_action
        self.assertEqual(offline_hint("नोटपैड शुरू करो"), "Open Notepad")
        self.assertIsNone(local_action("नोटपैड शुरू करो"))
        for phrase in ("do not open Chrome", "open notepad and delete all files", "search youtube"):
            self.assertIsNone(offline_hint(phrase))
        self.assertEqual(evaluate(load_model())["wrong_app"], 0)


class DryRunTests(unittest.TestCase):
    def test_supported_plan_and_offline_boundary(self):
        from ari_preview import preview_action
        self.assertEqual(preview_action("Chrome खोल दो"), None)
        self.assertEqual(preview_action("Chrome खोलो", offline=True),
                         {"name": "Chrome", "via": "Windows", "url": ""})
        self.assertIsNone(preview_action("Open YouTube", offline=True))
        self.assertEqual(preview_action("go to chrome and open youtube"),
                         {"name": "Youtube", "via": "Chrome", "url": "https://www.youtube.com/"})
        self.assertIsNone(preview_action("click anywhere and run powershell"))

    @patch("ari_preview.launch_local")
    @patch("ari_preview.launch_browser")
    @patch("ari_preview.messagebox.askyesno")
    def test_dry_run_send_never_launches_or_contacts_provider(self, confirm, browser, local):
        from unittest.mock import Mock
        from ari_preview import AriPreview
        ui = AriPreview.__new__(AriPreview)
        ui.session = Session("English", "", "", "", offline=True)
        ui.entry, ui.preview_only, ui.add, ui.send_text = Mock(), Mock(), Mock(), Mock()
        ui.preview_only.get.return_value = True
        ui.entry.get.return_value = "Open Notepad"
        ui.speaking = False
        ui.local_enabled, ui.quick_open = Mock(), Mock()
        ui.send()
        ui.add.assert_called_with("Ari", "Would open Notepad via Windows.\nNothing was opened or sent.")
        for action in (confirm, browser, local, ui.send_text):
            action.assert_not_called()


class LocalVisionTests(unittest.TestCase):
    @patch("ari_preview.read_response", return_value=b'{"message":{"content":"A settings window."}}')
    def test_png_question_uses_localhost_and_no_keys(self, send):
        from ari_preview import inspect_with_local_vision
        self.assertEqual(inspect_with_local_vision(b"sample", "qwen2.5vl:3b", "What is visible?", "English"),
                         "A settings window.")
        url, data, headers, _ = send.call_args.args
        self.assertEqual(url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(headers, {})
        self.assertEqual(data["messages"][1]["images"], ["c2FtcGxl"])
        self.assertFalse(data["stream"])

    @patch("ari_preview.read_response")
    def test_rejects_nonapproved_cloud_model(self, send):
        from ari_preview import inspect_with_local_vision
        with self.assertRaises(ValueError):
            inspect_with_local_vision(b"sample", "vision:cloud", "", "English")
        send.assert_not_called()

    def test_screenshot_size_and_format_guard(self):
        from ari_preview import read_screenshot
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.png"
            path.write_bytes(b"not a png")
            with self.assertRaises(ValueError):
                read_screenshot(path)
            header = bytes.fromhex("89504e470d0a1a0a0000000d49484452")
            path.write_bytes(header + (65535).to_bytes(4, "big") + (65535).to_bytes(4, "big") + bytes(9))
            with self.assertRaises(ValueError):
                read_screenshot(path)


class OllamaTextTests(unittest.TestCase):
    @patch("ari_preview.read_response")
    def test_text_uses_loopback_without_api_keys(self, req):
        from ari_preview import OLLAMA
        req.side_effect = [b'{"models":[{"name":"gemma3:4b","size":100}]}',
                           b'{"message":{"content":"Namaste"}}']
        self.assertEqual(chat(Session("हिन्दी", OLLAMA, "gemma3:4b", ""), []), "Namaste")
        self.assertEqual(req.call_args_list[0].args[:3],
                         ("http://127.0.0.1:11434/api/tags", None, {}))
        self.assertEqual(req.call_args.args[0], "http://127.0.0.1:11434/api/chat")
        self.assertEqual(req.call_args.args[2], {})

    def test_rejects_cloud_alias_and_relay_for_local_provider(self):
        from ari_preview import OLLAMA
        for s in (Session("English", OLLAMA, "gemma:cloud", ""),
                  Session("English", OLLAMA, "gemma3:4b", "unexpected-key"),
                  Session("English", OLLAMA, "gemma3:4b", "", "https://ari.onrender.com")):
            with self.assertRaises(ValueError):
                validate(s)

    @patch("ari_preview.read_response", return_value=b'{"models":[{"name":"gemma3:4b","size":100},{"name":"not-local","size":0},{"name":"alias","size":1,"remote_host":"example.com"},{"name":"some:cloud","size":1}]}')
    def test_installed_list_excludes_cloud_and_nonlocal_models(self, req):
        from ari_preview import installed_ollama_models
        self.assertEqual(installed_ollama_models(), ("gemma3:4b",))

    def test_hugging_face_cloud_has_fixed_host_and_own_key(self):
        url, body, headers = make_chat_request(Session("English", "Hugging Face", "google/gemma-3", "hf-test"), [])
        self.assertEqual(url, "https://router.huggingface.co/v1/chat/completions")
        self.assertEqual(headers["Authorization"], "Bearer hf-test")
        self.assertNotIn("hf-test", str(body))


class QuickOpenTests(unittest.TestCase):
    def test_only_preapproved_app_and_homepage_skip(self):
        from ari_preview import browser_action, can_skip_confirmation, local_action
        chrome = local_action("Open Chrome")
        home = browser_action("Open Chrome and open YouTube")
        self.assertEqual(home, ("youtube", "https://www.youtube.com/", True))
        self.assertTrue(can_skip_confirmation(chrome, None, True, True))
        self.assertTrue(can_skip_confirmation(None, home, True, True))
        self.assertFalse(can_skip_confirmation(None, home, True, False))
        self.assertFalse(can_skip_confirmation(None, home, False, True))
        self.assertFalse(can_skip_confirmation(None, browser_action("search YouTube for nursery rhymes"), True, True))
        self.assertFalse(can_skip_confirmation(("Shell", "cmd.exe"), None, True, True))

    @patch("ari_preview.launch_browser")
    @patch("ari_preview.messagebox.askyesno")
    def test_user_homepage_command_fires_once_without_prompt(self, prompt, browser):
        from unittest.mock import Mock
        from ari_preview import AriPreview
        ui = AriPreview.__new__(AriPreview)
        ui.session = Session("English", "", "", "", offline=True)
        ui.entry, ui.preview_only, ui.add, ui.send_text = Mock(), Mock(), Mock(), Mock()
        ui.local_enabled, ui.quick_open, ui.record_action = Mock(), Mock(), Mock()
        ui.local_enabled.get.return_value = ui.quick_open.get.return_value = True
        ui.preview_only.get.return_value = False
        ui.entry.get.return_value = "Open Chrome and open YouTube"
        ui.speaking = False
        ui.send()
        browser.assert_called_once_with(("youtube", "https://www.youtube.com/", True))
        prompt.assert_not_called()
        ui.send_text.assert_not_called()

    def test_low_risk_builtin_apps_are_launch_only(self):
        from ari_preview import can_skip_confirmation, local_action
        for command in ("open paint", "open file explorer", "सेटिंग्स खोलो"):
            self.assertTrue(can_skip_confirmation(local_action(command), None, True, True))
        for command in ("open file explorer and delete the files", "open settings and disable antivirus",
                        "open an arbitrary executable"):
            self.assertIsNone(local_action(command))
