import os
import tempfile
import unittest

import main

MBOX = """From a Thu Jan  1 00:00:00 2026
From: A <news@a.example>
Subject: un
Date: Tue, 06 Jan 2026 10:00:00 +0100
List-Unsubscribe: <https://a.example/1>

Bonjour

From b Thu Jan  1 00:00:00 2026
From: A <news@a.example>
Subject: deux
Date: Wed, 07 Jan 2026 10:00:00 -0000
List-Unsubscribe: <https://a.example/2>

Bonjour

From c Thu Jan  1 00:00:00 2026
From: A <news@a.example>
Subject: trois
Date: date illisible
List-Unsubscribe: <https://a.example/3>

Bonjour

From d Thu Jan  1 00:00:00 2026
From: B <news@b.example>
Subject: quatre
Date: Thu, 08 Jan 2026 10:00:00 +0100
List-Unsubscribe: <https://b.example/1>

Bonjour
"""

XML = """<Export>
<Message><Subject>sur deux
lignes</Subject><From>news@a.example</From><Body>promo</Body></Message>
<Message><Subject>suivant</Subject><From>news@b.example</From><Body>promo</Body></Message>
</Export>"""


class ReadingTest(unittest.TestCase):
    def parse(self, name, content):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        with open(os.path.join(folder.name, name), 'w', encoding='utf-8') as f:
            f.write(content)
        parser = main.EmailExportParser(folder.name)
        parser.set_status_callback(lambda message: None)
        parser.parse_export()
        return parser, folder.name

    def test_mixed_dates_do_not_stop_the_mbox(self):
        parser, folder = self.parse('test.mbox', MBOX)
        self.assertEqual(parser.total_emails_processed, 4)
        self.assertEqual(parser.unsubscribe_urls['a.example']['url'], 'https://a.example/2')

        report = os.path.join(folder, 'report.csv')
        parser.generate_deletion_report(report)
        with open(report, encoding='utf-8') as f:
            self.assertIn('a.example,3,2026-01-06 10:00:00,2026-01-07 10:00:00', f.read())

    def test_one_bad_message_does_not_stop_the_mbox(self):
        analyze = main.EmailExportParser._analyze_email

        def fail_on_first(parser, msg):
            if msg['Subject'] == 'un':
                raise ValueError('message illisible')
            analyze(parser, msg)

        main.EmailExportParser._analyze_email = fail_on_first
        self.addCleanup(setattr, main.EmailExportParser, '_analyze_email', analyze)
        parser, _ = self.parse('test.mbox', MBOX)
        self.assertEqual(parser.total_emails_processed, 3)

    def test_malformed_dates_keep_the_message(self):
        for date in ('Mar, 06 fév 2026', 'Tue, 06 Jan 99999999999999999999 10:00:00 +0100'):
            parser, _ = self.parse('test.mbox', MBOX.replace('date illisible', date))
            self.assertEqual(parser.total_emails_processed, 4, date)
            dates = [e['date'] for e in parser.commercial_emails['a.example']]
            self.assertIn('Unknown', dates, date)

    def test_multiline_xml_subject(self):
        parser, _ = self.parse('outlook.xml', XML)
        self.assertEqual(parser.total_emails_processed, 2)


if __name__ == '__main__':
    unittest.main()
