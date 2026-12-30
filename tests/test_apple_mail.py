import os
import tempfile
import unittest

import main


class AppleMailTest(unittest.TestCase):
    def test_mbox_file_without_extension(self):
        with tempfile.TemporaryDirectory() as folder:
            os.mkdir(os.path.join(folder, 'Boite.mbox'))
            with open(os.path.join(folder, 'Boite.mbox', 'mbox'), 'w') as f:
                f.write('From x\nFrom: news@a.example\n\npromo\n')

            parser = main.EmailExportParser(folder)
            parser.set_status_callback(lambda message: None)
            parser.parse_export()
            self.assertEqual(parser.total_emails_processed, 1)


if __name__ == '__main__':
    unittest.main()
