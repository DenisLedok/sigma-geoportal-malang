"""Unit tests for pure SIGMA formatting helpers."""
import unittest

from sigma_core.formatting import angka, bersih, html


class FormattingTests(unittest.TestCase):
    def test_angka_uses_indonesian_separators(self):
        self.assertEqual(angka(1234567.5, 1), "1.234.567,5")

    def test_angka_handles_missing_values(self):
        self.assertEqual(angka(float("nan")), "—")

    def test_bersih_trims_text(self):
        self.assertEqual(bersih("  Kota Malang  "), "Kota Malang")

    def test_bersih_handles_empty_values(self):
        self.assertEqual(bersih("   "), "—")

    def test_html_escapes_untrusted_text(self):
        self.assertEqual(html('<script>alert("x")</script>'),
                         "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;")


if __name__ == "__main__":
    unittest.main()
