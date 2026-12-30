import os
import tempfile
import unittest

import main


class ProgressTest(unittest.TestCase):
    def test_bar_follows_the_messages_of_an_mbox(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ('a.mbox', 'b.mbox'):
                with open(os.path.join(folder, name), 'w') as f:
                    f.write('From x\nFrom: news@a.example\n\npromo\n\n' * 200)

            values = []
            parser = main.EmailExportParser(folder)
            parser.set_status_callback(lambda message: None)
            parser.set_progress_callback(lambda current, total: values.append(100 * current // total))
            parser.parse_export()
            self.assertEqual(sorted(set(values)), [0, 25, 50, 75, 100])
            self.assertEqual(values, sorted(values))


if __name__ == '__main__':
    unittest.main()
