"""Small static Pages deployment gate for the FA release paths."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

BASE = "https://www.finanz-adjust.de"
REQUIRED = {
    "/": ("main", "inhalt"),
    "/maerkte/": ("main", "inhalt"),
    "/wissen/": ("main", "inhalt"),
    "/wissen/etf-sparplan/": ("main", "inhalt"),
    "/watchlist/": ("main", "inhalt"),
    "/newsletter/": ("form", "fanl-f"),
    "/etf-kostencheck/": ("main", "inhalt"),
    "/berichte/": ("main", "inhalt"),
    "/nachrichten/": ("main", "inhalt"),
}

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = set()
        self.canonicals = []
        self.links = set()
        self.headlines = 0
        self.landmarks = 0

    def handle_starttag(self, tag, attrs):
        p = dict(attrs)
        if p.get("id"):
            self.tags.add((tag,p["id"]))
        if tag == "main":
            self.landmarks += 1
        if tag == "h1":
            self.headlines += 1
        if tag == "link" and p.get("rel") == "canonical":
            self.canonicals.append(p.get("href"))
        if tag == "a" and "href" in p:
            self.links.add(p["href"])

def verify(out):
    sitemap = ET.parse(out / "sitemap.xml")
    urls = {e.text for e in sitemap.findall(".//{*}url/{*}loc")}
    parsed = {}
    for route, key in REQUIRED.items():
        path = out / route.strip("/") / "index.html"
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        if key not in page.tags or page.headlines != 1 or page.landmarks != 1 or page.canonicals != [BASE + route] or BASE + route not in urls:
            raise ValueError(f"generated FA page contract failed: {route}")
        parsed[route] = page
    campaign_pdf = "/downloads/fa-funnel-etf-kostencheck.pdf"
    if campaign_pdf not in parsed["/etf-kostencheck/"].links:
        raise ValueError("the free ETF worksheet link is absent")
    with (out / campaign_pdf.lstrip("/")).open("rb") as f:
        if f.read(5) != b"%PDF-":
            raise ValueError("the ETF worksheet is not a PDF")
    if "/berichte/aktuell.pdf" not in parsed["/berichte/"].links:
        raise ValueError("the public daily report link is absent")
    for route in ["/newsletter-bestaetigt/","/abmelden/"]:
        if BASE + route in urls:
            raise ValueError(f"mail utility exposed in sitemap: {route}")
    if "/nachrichten/seite-2/" in parsed["/nachrichten/"].links:
        p = out / "nachrichten/seite-2/index.html"
        if not p.is_file():
            raise ValueError("archive next page points to a missing page")
    print(f"FA release: {len(REQUIRED)} routes, sitemap and free PDF contract checked")

if __name__ == "__main__":
    verify(Path(sys.argv[1] if len(sys.argv)>1 else "site/out"))
