"""Static-content integration and calculation smoke tests (stdlib only)."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlparse
import unittest

import fa_pillars as pillars

BASE = "https://www.finanz-adjust.de"

class Sketch(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.hrefs = []
        self.ids = []
    def handle_starttag(self, tag, attrib):
        attrs = dict(attrib)
        self.tags.append(tag)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a' and attrs.get('href'):
            self.hrefs.append(attrs['href'])

class PillarTests(unittest.TestCase):
    def test_examples(self):
        for rate, expected in ((-2,19760.0392),(0,24000),(4,36384.1729),(7,50753.6377)):
            self.assertAlmostEqual(pillars.model_end(rate), expected, places=3)
            query = parse_qs(urlparse(pillars.scenario_url(rate)).query)
            self.assertEqual(query, {"capital": ["0"], "payment": ["100"], "rate": [str(rate)], "years": ["20"]})
        self.assertAlmostEqual(pillars.model_end(4)/1.02**20, 24485.5053, places=3)
        html = pillars.depot()
        for cost in ('4,90 €', '25,50 €', '58,80 €', '42,00 €', '235,20 €', '96,00 €'):
            self.assertIn(cost, html)

    def test_build(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            urls = []
            seen = set()
            def writer(route, title, desc, body, ld, act, crumbs):
                self.assertNotIn(title, seen)
                self.assertNotIn(desc, seen)
                seen.update((title, desc))
                self.assertEqual(act, pillars.HUB)
                self.assertEqual(crumbs[-1][0], route)
                self.assertEqual(ld[0]["@type"], "CollectionPage" if route == pillars.HUB else "Article")
                if route != pillars.HUB:
                    self.assertEqual(ld[0]["mainEntityOfPage"], BASE+route)
                p = out / route.strip("/") / "index.html"
                p.parent.mkdir(parents=True)
                p.write_text(f'<head><title>{escape(title)}</title></head><body>{body}</body>', encoding='utf-8')
                return BASE + route
            pillars.build_fa_pillars(writer, urls, out, BASE)
            self.assertEqual(urls, [BASE+path for path in pillars.PAGES])
            self.assertGreater((out / 'fa-pillars.css').stat().st_size, 200)
            for route in pillars.PAGES:
                p = out / route.strip("/") / "index.html"
                raw = p.read_text(encoding='utf-8')
                doc = Sketch()
                doc.feed(raw)
                self.assertEqual(doc.tags.count('h1'), 1)
                self.assertEqual(doc.tags.count('main'), 1)
                self.assertEqual(len(doc.ids), len(set(doc.ids)))
                self.assertEqual(raw.count(pillars.CSS), 1)
                self.assertNotIn("iframe", doc.tags)
                self.assertNotIn("script", doc.tags)
                for ref in doc.hrefs:
                    if ref.startswith('#'):
                        self.assertIn(ref[1:], doc.ids)
                if route == pillars.HUB:
                    self.assertTrue(set(pillars.CARDS).issubset(doc.hrefs))
                else:
                    self.assertIn('/redaktion/', doc.hrefs)
                    self.assertNotIn('/transparenz/', doc.hrefs)
                    self.assertTrue(any(ref.startswith('https://') for ref in doc.hrefs))

    def test_reciprocal_patch_idempotent(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            for route in ('/rechner/sparplan/', '/maerkte/'):
                p = out / route.strip("/") / 'index.html'
                p.parent.mkdir(parents=True)
                body = '<main>Tool</main>' if route.startswith('/rechner/') else '<div>Market</div>'
                p.write_text('<head></head><body>' + body + '<footer></footer></body>',encoding='utf-8')
            pillars.attach_fa_pillar_links(out)
            pillars.attach_fa_pillar_links(out)
            raw = (out / 'rechner/sparplan/index.html').read_text(encoding='utf-8')
            self.assertEqual(raw.count('data-fa-pillar-related'), 1)
            self.assertEqual(raw.count(pillars.CSS), 1)
            self.assertIn('</aside></main>', raw)
            self.assertIn(f'href="{pillars.ETF}"', raw)
            raw = (out / 'maerkte/index.html').read_text(encoding='utf-8')
            self.assertIn('</aside><footer>', raw)
            self.assertIn(f'href="{pillars.MARKETS}"', raw)

if __name__ == "__main__":
    unittest.main()
