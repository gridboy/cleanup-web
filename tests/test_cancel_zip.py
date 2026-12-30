import os
import tempfile
import unittest
import zipfile

import main


class CancelZipTest(unittest.TestCase):
    def count_after_cancel(self, name, content, trigger):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, name)
            if name.endswith('.zip'):
                with zipfile.ZipFile(path, 'w') as z:
                    for i in range(30):
                        z.writestr(f'{i}.eml', content)
            else:
                with open(path, 'w') as f:
                    f.write(content)

            parser = main.EmailExportParser(folder)

            def cancel(message):
                if trigger in message:
                    parser.cancelled = True

            parser.set_status_callback(cancel)
            parser.parse_export()
            return parser.total_emails_processed

    def test_cancel_inside_a_zip(self):
        self.assertEqual(
            self.count_after_cancel('outlook.zip', 'From: news@a.example\n\npromo\n', 'file 10/30'), 9)

    def test_cancel_inside_an_xml(self):
        message = '<Message><From>news@a.example</From><Body>promo</Body></Message>'
        self.assertEqual(
            self.count_after_cancel('outlook.xml', f'<Export>{message * 250}</Export>', 'email 101/250'), 101)


if __name__ == '__main__':
    unittest.main()
