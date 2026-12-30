import os
import tempfile
import unittest
import zipfile

import main

MESSAGE = 'From: news@a.example\nSubject: s\n\npromo\n'


class ZipTest(unittest.TestCase):
    def test_takeout_and_outlook_zips(self):
        with tempfile.TemporaryDirectory() as folder:
            with zipfile.ZipFile(os.path.join(folder, 'takeout-2026.zip'), 'w') as z:
                z.writestr('Takeout/Mail/All mail.mbox', 'From x\n' + MESSAGE)
            with zipfile.ZipFile(os.path.join(folder, 'outlook.zip'), 'w') as z:
                z.writestr('a.EML', MESSAGE)

            # A folder of the user, with the name the tool used to delete
            kept = os.path.join(folder, 'temp_outlook_extract')
            os.mkdir(kept)
            open(os.path.join(kept, 'notes.txt'), 'w').close()

            parser = main.EmailExportParser(folder)
            parser.set_status_callback(lambda message: None)
            parser.parse_export()

            self.assertEqual(parser.total_emails_processed, 2)
            self.assertEqual(os.listdir(kept), ['notes.txt'])


if __name__ == '__main__':
    unittest.main()
