import unittest

from dot_tts.engine import choose_language


class LanguageTests(unittest.TestCase):
    def test_dot_replies_in_german(self):
        for text in ("Licht aus.", "Das Fenster ist offen.", "Heute sind es 22 Grad."):
            with self.subTest(text=text):
                self.assertEqual(choose_language(text), "de")

    def test_dot_replies_in_english(self):
        for text in ("Lights off.", "The window is open.", "I'll set a timer for five minutes."):
            with self.subTest(text=text):
                self.assertEqual(choose_language(text), "en")

    def test_ambiguous_numbers_default_to_german(self):
        self.assertEqual(choose_language("22:30"), "de")

    def test_language_override(self):
        self.assertEqual(choose_language("Okay.", "en"), "en")
        self.assertEqual(choose_language("The window is open.", "de"), "de")
