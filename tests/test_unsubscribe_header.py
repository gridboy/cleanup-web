import email
import time
import unittest

import main


class UnsubscribeHeaderTest(unittest.TestCase):
    def link(self, header, body='bonjour'):
        parser = main.EmailExportParser()
        raw = f'From: news@a.example\nList-Unsubscribe: {header}\n\n{body}\n'
        parser._analyze_email(email.message_from_bytes(raw.encode()))
        return parser.commercial_emails['a.example'][0]['unsubscribe_url']

    def test_accent_in_header_keeps_the_message(self):
        self.assertEqual(self.link('<https://a.example/1>, "désabonnement"'), 'https://a.example/1')

    def test_mailto_is_used_without_web_link(self):
        self.assertEqual(self.link('<mailto:stop@a.example>'), 'mailto:stop@a.example')
        self.assertEqual(self.link('<mailto:stop@a.example>, <https://a.example/1>'), 'https://a.example/1')
        self.assertEqual(self.link('<mailto:stop@a.example>', 'unsubscribe https://a.example/2'),
                         'https://a.example/2')

    def test_hostile_header_stays_fast(self):
        start = time.perf_counter()
        self.link('<http://' * 20_000)
        self.assertLess(time.perf_counter() - start, 2)


if __name__ == '__main__':
    unittest.main()
