import os
import tempfile
import unittest

import main


class LettersTest(unittest.TestCase):
    def letters(self, sender, language):
        parser = main.EmailExportParser()
        parser.commercial_emails['a.example'].append({'from_email': sender})
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'letters.txt')
            parser.generate_deletion_instructions(path, language=language)
            with open(path, encoding='utf-8') as f:
                return f.read()

    def test_recipient_in_each_language(self):
        self.assertIn('To: contact@a.example', self.letters('contact@a.example', 'en'))
        self.assertIn('À: contact@a.example', self.letters('contact@a.example', 'fr'))
        both = self.letters('contact@a.example', 'both')
        self.assertIn('To: contact@a.example', both)
        self.assertIn('À: contact@a.example', both)

    def test_no_reply_address(self):
        for sender in ('noreply@a.example', 'no-reply@a.example', 'do_not_reply@a.example',
                       'donotreply@a.example', 'ne-pas-repondre@a.example'):
            letters = self.letters(sender, 'fr')
            self.assertNotIn(sender, letters)
            self.assertIn('politique de confidentialité de a.example', letters)

    def test_similar_address_is_kept(self):
        self.assertIn('À: notifications@a.example', self.letters('notifications@a.example', 'fr'))


if __name__ == '__main__':
    unittest.main()
