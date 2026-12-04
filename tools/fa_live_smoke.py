"""Read-only public smoke checker. Never submits forms or makes purchases."""
import concurrent.futures
from datetime import datetime, timezone
import sys
import urllib.request
import xml.etree.ElementTree as ET

BASE = "https://www.finanz-adjust.de"
MARKS = {
    "/": ("Versteh, was die", "fa-home.css", '/watchlist/', '/etf-kostencheck/'),
    "/wissen/": ("/wissen/etf-sparplan/", "/wissen/depotkosten/", "/wissen/maerkte-verstehen/"),
    "/wissen/etf-sparplan/": ("ETF-Sparplan", "/rechner/sparplan/"),
    "/watchlist/": ("fa-watchlist.js",),
    "/aktien/apple/": ("fa-watchlist.js",),
    "/newsletter/": ("fanl-f", "Wochenbriefing"),
    "/etf-kostencheck/": ("Arbeitsblatt herunterladen", "/downloads/fa-funnel-etf-kostencheck.pdf", "/newsletter/"),
    "/werben/": ("Wochenbriefing-Sponsoring",),
    "/nachrichten/": ("Nachrichtenseiten",),
    "/sitemap.xml": (),
    "/downloads/fa-funnel-etf-kostencheck.pdf": (),
    "/berichte/aktuell.pdf": (),
}
def check(path):
    stamp = str(int(datetime.now(timezone.utc).timestamp()))
    request = urllib.request.Request(BASE + path + "?fa_check=" + stamp, headers={"Cache-Control":"no-cache", "User-Agent":"FA-public-release-check"})
    with urllib.request.urlopen(request, timeout=16) as r:
        if r.status != 200: raise ValueError(f"{path}: HTTP {r.status}")
        b = r.read(7_500_000)
        if path.endswith(".pdf"):
            if not b.startswith(b"%PDF-") or len(b)<4000: raise ValueError(f"{path}: invalid PDF")
        elif path == "/sitemap.xml":
            urls = {e.text for e in ET.fromstring(b).findall(".//{*}url/{*}loc")}
            for p in ("/wissen/","/etf-kostencheck/","/watchlist/"):
                if BASE+p not in urls: raise ValueError(f"{p} missing from sitemap")
            for p in ("/newsletter-bestaetigt/","/abmelden/"):
                if BASE+p in urls: raise ValueError(f"{p} unexpectedly in sitemap")
        else:
            html = b.decode("utf-8")
            for marker in MARKS[path]:
                if marker not in html: raise ValueError(f"{path}: {marker!r} absent")
        return f"{r.status} {path} ({len(b)} bytes)"

if __name__ == "__main__":
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futures = {pool.submit(check,path):path for path in MARKS}
        for f in concurrent.futures.as_completed(futures):
            try: print(f.result())
            except Exception as e: failed.append(futures[f]);print(f"{futures[f]}: {e}",file=sys.stderr)
    sys.exit(bool(failed))
