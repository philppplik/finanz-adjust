from pathlib import Path
from tempfile import TemporaryDirectory
import re
import unittest

import newsletter_fa as briefing


def ratio(a, b):
    def luminance(rgb):
        srgb = [int(rgb[i:i+2], 16) / 255 for i in (0, 2, 4)]
        lin = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in srgb]
        return sum(k*c for k, c in zip((.2126, .7152, .0722), lin))
    x, y = sorted((luminance(a), luminance(b)))
    return (y + .05) / (x + .05)


class TestNewsletterBuild(unittest.TestCase):
    def test_only_signup_page_is_in_sitemap(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            def page(url, title, description, body, **kwargs):
                path = out / url.lstrip("/") / "index.html"
                path.parent.mkdir(parents=True)
                path.write_text('<meta name="robots" content="index,follow,max-image-preview:large">' + body,
                                encoding="utf-8")
                return "https://www.finanz-adjust.de" + url
            self.assertEqual(briefing.build(page, out), ["https://www.finanz-adjust.de/newsletter/"])
            self.assertIn('content="index,follow,max-image-preview:large"',
                          (out / "newsletter/index.html").read_text())
            for slug in ("newsletter-bestaetigt", "abmelden"):
                self.assertIn('content="noindex,follow"', (out / slug / "index.html").read_text())

    def test_explicit_consent_and_no_javascript_fallback(self):
        self.assertIn(briefing.CONSENT, briefing.FORM)
        self.assertRegex(briefing.FORM, r'<input type="checkbox" id="fanl-c" required>')
        self.assertRegex(briefing.FORM, r'<form[^>]+method="post"[^>]+hidden>')
        self.assertIn("<noscript>", briefing.FORM)
        self.assertIn('role="status" aria-atomic="true"', briefing.FORM)
        self.assertIn('href="/berichte/"', briefing.FORM)
        self.assertIn('keine verschickte Newsletter-Ausgabe', briefing.FORM)

    def test_feedback_color_fallbacks_on_card(self):
        for state, dark, token in (("ok", "2fbb92", "up"), ("err", "f27070", "dn")):
            light_rule = re.search(r'\.msg\.' + state + r' \{color:#([0-9a-f]{6})\}', briefing.CSS)
            self.assertIsNotNone(light_rule)
            self.assertGreaterEqual(ratio(light_rule.group(1), "ffffff"), 4.5)
            self.assertIn(f"html[data-theme=dark] .fanl .msg.{state} {{color:var(--{token},#{dark})}}",
                          briefing.CSS)
            self.assertGreaterEqual(ratio(dark, "252525"), 4.5)
        self.assertGreaterEqual(ratio("a2a2a2", "252525"), 4.5)

    def test_payload_preserves_existing_endpoint(self):
        self.assertIn('fetch("' + briefing.API + '",', briefing.FORM)
        self.assertIn('email:email.value,consent:consent.checked,website:trap.value', briefing.FORM)

if __name__ == "__main__":
    unittest.main()
