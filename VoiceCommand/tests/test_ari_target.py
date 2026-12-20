import json
import unittest
from unittest.mock import patch

from ari_preview import LOCAL_VISION_MODELS, locate_png_target, preview_box


class TargetPreviewTests(unittest.TestCase):
    def test_valid_and_no_target(self):
        self.assertEqual(preview_box('{"box":[0,25,900,999]}'), (0,25,900,999))
        self.assertIsNone(preview_box('{"box":null}'))

    def test_reject_invalid_or_active_results(self):
        for bad in (
            '{"box":[0,0,1001,2]}', '{"box":[1,2,1,5]}',
            '{"box":[true,0,4,5]}', '{"box":[0,0,4.0,5]}', '{"box":null,"click":true}',
            'Click at 10,20',
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                preview_box(bad)

    @patch('ari_preview.read_response')
    def test_uses_only_loopback_and_returns_image_and_box(self, read):
        read.return_value = json.dumps({"message":{"content":'{"box":[0,0,100,100]}'}}).encode()
        self.assertEqual(locate_png_target(b'user-chosen', LOCAL_VISION_MODELS[0], 'Save'),
                         (b'user-chosen', (0,0,100,100)))
        url, body, headers, _ = read.call_args.args
        self.assertEqual(url, 'http://127.0.0.1:11434/api/chat')
        self.assertEqual(headers, {})
        self.assertEqual(body['format'], 'json')
        self.assertEqual(body['messages'][1]['content'], 'Save')
