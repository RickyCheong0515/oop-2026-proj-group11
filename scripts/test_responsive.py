"""Check viewport scaling and the generated HTML customization."""
import unittest
from build_web import fit_size, responsive_html


class ResponsiveTests(unittest.TestCase):
    def test_original(self):
        self.assertEqual(fit_size(960, 640), (960, 640, 1))

    def test_double_size_doubles_visible_speed(self):
        w, h, scale = fit_size(1920, 1280)
        self.assertEqual((w, h), (1920, 1280))
        self.assertEqual(330 * scale, 660)
        self.assertAlmostEqual(w / (330 * scale), 960 / 330)

    def test_wide_viewport_fits_height(self):
        self.assertEqual(fit_size(1920, 1080), (1620, 1080, 1.6875))

    def test_portrait_viewport_fits_width(self):
        w, h, scale = fit_size(390, 844)
        self.assertAlmostEqual(w, 390)
        self.assertAlmostEqual(h, 260)
        self.assertAlmostEqual(w / (330 * scale), 960 / 330)

    def test_css_is_centered_and_keeps_aspect(self):
        html = responsive_html("<html><head><script>config={fb_ar : 1.77}</script></head><body></body></html>")
        self.assertIn('id="star-defender-responsive"', html)
        self.assertIn("fb_ar : 1.5", html)
        self.assertIn('aspect-ratio: 960 / 640', html)
        self.assertIn('150.0000000000dvh', html)
        self.assertIn('66.6666666667vw', html)
        self.assertIn('translate(-50%, -50%)', html)
        self.assertEqual(responsive_html(html), html)


if __name__ == "__main__":
    unittest.main()
