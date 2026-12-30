import time
import unittest

from main import find_unsubscribe_url


class UnsubscribeUrlTest(unittest.TestCase):
    def check(self, content, expected):
        self.assertEqual(find_unsubscribe_url(content), expected)

    def test_other_link_nearby(self):
        self.check('Suivez-nous https://social.example/a | Unsubscribe https://a.example/unsubscribe?id=1',
                   'https://a.example/unsubscribe?id=1')

    def test_html_link(self):
        self.check('<a href="https://social.example/a">Suivre</a> '
                   '<a class="x" href="https://a.example/u?a=1&amp;b=2">Se <b>d&eacute;sabonner</b></a>',
                   'https://a.example/u?a=1&b=2')

    def test_closest_link_in_text(self):
        self.check('https://social.example/a - Pour vous désinscrire : https://a.example/u/1.',
                   'https://a.example/u/1')

    def test_no_unsubscribe_link(self):
        self.check('Bonjour https://a.example/page', None)
        self.check('Unsubscribe', None)

    def test_body_full_of_angle_brackets(self):
        for tag in ('<', '<a '):
            with self.subTest(tag=tag):
                start = time.perf_counter()
                self.check(tag * (100_000 // len(tag)), None)
                self.assertLess(time.perf_counter() - start, 2)


if __name__ == '__main__':
    unittest.main()
