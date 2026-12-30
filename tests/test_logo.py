import os
import unittest

import main


class LogoTest(unittest.TestCase):
    def test_logo_is_found_from_any_folder(self):
        self.assertTrue(os.path.isabs(main.LOGO_PATH))
        self.assertTrue(os.path.isfile(main.LOGO_PATH))


if __name__ == '__main__':
    unittest.main()
