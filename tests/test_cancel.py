import os
import tempfile
import unittest

import main


class CancelTest(unittest.TestCase):
    def test_cancel_inside_an_mbox(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ('a.mbox', 'b.mbox'):
                with open(os.path.join(folder, name), 'w') as f:
                    f.write('From x\nFrom: news@a.example\n\npromo\n\n' * 250)

            parser = main.EmailExportParser(folder)

            def cancel_at_second_batch(message):
                if message.startswith('Processing email 101/'):
                    parser.cancelled = True

            parser.set_status_callback(cancel_at_second_batch)
            parser.parse_export()
            self.assertEqual(parser.total_emails_processed, 101)


if __name__ == '__main__':
    unittest.main()
