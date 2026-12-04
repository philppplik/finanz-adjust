"""Extra rich-media sections for the finanz adjust /berichte/ landing page.
The teaser uses the actual downloadable PDF and archive, never a separate market ranking.
No tracking, no network, no invented audience numbers. Standard library, optional system pdftoppm/pdfinfo."""
from pathlib import Path
import html, re, shutil, subprocess, tempfile

e = html.escape
de = lambda v, d=0: ('{:,.%df}' % d).format(v).replace(',', 'X').replace('.', ',').replace('X', '.')

ICON = {
 'free': '<path d="M12 3v18M16.5 7.5c-.8-1.2-2.3-1.8-4.5-1.8-2.4 0-4 1.100-4 2.800 0 4 8.500 1.800 8.500 5.800 0 1.700-1.700 2.900-4.500 2.900-2.200 0-3.900-.7-4.800-2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
 'lock': '<rect x="5" y="10.500" width="14" height="9.500" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 10.500V8a4 4 0 0 1 8 0v2.500" fill="none" stroke="currentColor" stroke-width="1.8"/>',
 'chart': '<path d="M4 19V5M4 19h16M8 15l3.500-4 3 2.500L20 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
 'link': '<path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
 'print': '<path d="M7 9V4h10v5M7 17H5a1 1 0 0 1-1-1v-5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v5a1 1 0 0 1-1 1h-2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><rect x="7" y="14" width="10" height="6" rx="1" fill="none" stroke="currentColor" stroke-width="1.8"/>',
 'cal': '<rect x="4" y="5.500" width="16" height="14.500" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M4 10h16M8.500 3.500v4M15.500 3.500v4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
}
BENEFITS = [
 ('free', 'Gratis', 'Kein Abo, kein Kauf, keine Bezahlschranke. Das PDF öffnest du direkt.'),
 ('lock', 'Ohne Anmeldung', 'Kein Konto, kein E-Mail-Feld, kein Newsletter-Zwang.'),
 ('chart', 'Märkte auf einen Blick', 'Indizes, Devisen und bei vergleichbaren Kursen eine Auswertung je Handelsplatz.'),
 ('link', 'Quellen dabei', 'Datenquellen, Stand und Redaktionsschluss stehen im PDF.'),
 ('print', 'Für Papier und Bildschirm', 'Helles A4-Layout zum Lesen, Speichern und Drucken.'),
 ('cal', 'Tagesarchiv', 'Pro Berliner Kalendertag bleibt die erste erfolgreich erstellte Ausgabe erhalten.'),
]

def pdf_pages(pdf):
    if not (pdf.is_file() and shutil.which('pdfinfo')): return None
    try:
        out = subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True, timeout=20).stdout
        m = re.search(r'Pages:\s+(\d+)', out); return int(m.group(1)) if m else None
    except (OSError, subprocess.TimeoutExpired): return None

def page_thumbs(pdf, dest, limit=4):
    """Render the first pages of the real PDF; returns file names. Empty when no renderer is available."""
    if not (pdf.is_file() and shutil.which('pdftoppm')): return []
    try:
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(['pdftoppm', '-f', '1', '-l', str(limit), '-scale-to', '640', '-jpeg', '-jpegopt', 'quality=80', str(pdf), str(Path(tmp) / 'p')], capture_output=True, timeout=60)
            got = sorted(Path(tmp).glob('p-*.jpg'))
            if r.returncode != 0 or not got: return []
            for old in dest.glob('pdf-*.jpg'): old.unlink()
            names = []
            for i, g in enumerate(got, 1):
                shutil.copy2(g, dest / ('pdf-%d.jpg' % i)); names.append('pdf-%d.jpg' % i)
            return names
    except (OSError, subprocess.TimeoutExpired): return []

def stats(pdf, dates):
    items = [(str(len(dates)), 'Ausgaben im Archiv')] if dates else []
    n = pdf_pages(pdf)
    if n: items.append((str(n), 'Seiten im aktuellen PDF'))
    if pdf.is_file(): items.append((de(pdf.stat().st_size / 1024) + ' KB', 'Dateigröße'))
    if not items: return ''
    return '<ul class="rf-stats" aria-label="Zahlen zur Ausgabe">%s</ul><p class="rl-fine">Zahlen aus dem aktuellen Seitenbau und dem Archiv, keine Nutzer- oder Downloadzahlen.</p>' % ''.join('<li><b>%s</b><span>%s</span></li>' % (e(a), e(b)) for a, b in items)

MARKET_NOTE = (
    '<section class="rl-section"><p class="rl-tag">Kursstände richtig lesen</p>'
    '<h2>Ein PDF hält einen konkreten Stand fest.</h2><p>'
    'Die Erstellungszeit ist keine Kurszeit. Neu erstellte Berichte vergleichen Aktien nur '
    'innerhalb derselben Datenbasis je Handelsplatz. Fehlen vergleichbare Kurse, erscheint '
    'keine Rangliste. Frühere Archiv-Ausgaben bleiben unverändert.</p>'
    '<p><a href="/maerkte/">Zur Marktübersicht mit Kurszeiten</a></p></section>'
)

def thumbs_block(names):
    if not names: return ''
    figs = ''.join('<a href="/berichte/aktuell.pdf" aria-label="PDF öffnen, Seite %d"><img src="/assets/report-preview/%s" width="640" height="905" alt="Seite %d des aktuellen PDFs" loading="lazy"><span>Seite %d</span></a>' % (i, n, i, i) for i, n in enumerate(names, 1))
    return '<section class="rl-section"><p class="rl-tag">Echte Seiten</p><h2>Blätter durch die Ausgabe.</h2><div class="rf-pages">%s</div><p class="rl-fine">Die ersten %d Seiten des aktuellen PDFs, automatisch aus der Datei erzeugt.</p></section>' % (figs, len(names))

def benefits_block():
    cards = ''.join('<li><svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true">%s</svg><b>%s</b><span>%s</span></li>' % (ICON[k], e(t), e(d)) for k, t, d in BENEFITS)
    return '<section class="rl-section"><p class="rl-tag">Deine Vorteile</p><h2>Lesen. Speichern. Wiederfinden.</h2><ul class="rf-ben">%s</ul><p class="rl-fine">Das PDF enthält kein Tracking-Skript. Auf der Website gelten die Datenschutz- und Cookie-Einstellungen.</p></section>' % cards

CSS = '''
.rf-stats{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;padding:0;margin:0 0 6px}.rf-stats li{border:1px solid var(--rl-line);background:var(--rl-soft);border-radius:12px;padding:16px}.rf-stats b{display:block;font-size:30px;letter-spacing:-.03em;color:var(--rl-fg);font-variant-numeric:tabular-nums}.rf-stats span{font-size:13px;color:var(--rl-muted)}
.rf-ben{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.rf-ben li{border:1px solid var(--rl-line);background:var(--rl-bg);border-radius:14px;padding:20px;line-height:1.5}.rf-ben svg{display:block;color:var(--rl-ac);background:var(--rl-soft);border-radius:10px;padding:8px;box-sizing:content-box;margin-bottom:12px}.rf-ben b{display:block;font-size:16px;margin-bottom:6px;color:var(--rl-fg)}.rf-ben span{color:var(--rl-muted);font-size:13.5px}
.rf-pages{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.rf-pages a{display:block;text-decoration:none;color:var(--rl-muted);font-size:12px;text-align:center}.rf-pages img{width:100%;height:auto;display:block;border:1px solid var(--rl-line);border-radius:4px;box-shadow:0 6px 18px #0002;margin-bottom:8px;background:#fff}
@media(max-width:700px){.rf-ben{grid-template-columns:1fr}.rf-pages{grid-template-columns:repeat(2,minmax(0,1fr))}.rf-stats b{font-size:26px}}
'''

BEN_RX = re.compile(r'<section class="rl-section"><p class="rl-tag">Dein Überblick, ohne Umwege</p>.*?</section>', re.S)

def enhance(landing, root, out, dates, pdf_name='aktuell.pdf', stamp=''):
    """Enhance only the FA fragment with actual PDF pages and truthful metadata.

    root/stamp remain accepted for compatibility with the production builder.
    """
    out = Path(out)
    # The FA page builder now provides the document's single main landmark.
    # This markup is a fragment; the shared landing template stays untouched.
    opener = '<main class="rlp" data-brand="fa">'
    if opener in landing and landing.rstrip().endswith('</main>'):
        landing = landing.rstrip()[:-len('</main>')] + '</div>'
        landing = landing.replace(opener, '<div class="rlp" data-brand="fa">', 1)
    landing = landing.replace('Indizes und Marktbreite','Indizes und Kurszeiten')
    landing = landing.replace('Gewinner, Verlierer und Devisen','Devisen und vergleichbare Aktiengruppen, sofern verfügbar')
    # Online steht nur ein 14-Tage-Fenster (Hosting-Limit); das Vollarchiv bleibt im Repository.
    landing = landing.replace('Ein PDF pro Tag, dauerhaft auffindbar. Neueste Ausgabe zuerst.','Ein PDF pro Tag, neueste zuerst. Online stehen die Ausgaben der letzten 14 Tage; das vollständige Archiv bleibt dauerhaft im <a href="https://github.com/philppplik/finanz-adjust/tree/main/report-archive" rel="noopener">offenen Repository</a> erhalten.')
    landing = landing.replace('Ein PDF pro Tag, dauerhaft auffindbar.','Ein PDF pro Tag. Online stehen die letzten 14 Tage.')
    pdf = out / 'berichte' / pdf_name; dest = out / 'assets' / 'report-preview'; dest.mkdir(parents=True, exist_ok=True)
    (dest / 'landing-fa.css').write_text(CSS)
    names = page_thumbs(pdf, dest)
    # Never label leftovers from an older PDF as current screenshots.
    s = stats(pdf, dates)
    html_ = landing.replace('<link rel="stylesheet" href="/assets/report-preview/landing.css">', '<link rel="stylesheet" href="/assets/report-preview/landing.css"><link rel="stylesheet" href="/assets/report-preview/landing-fa.css">', 1)
    html_, n = BEN_RX.subn(lambda m: benefits_block() + (('<section class="rl-section"><p class="rl-tag">Die Ausgabe in Zahlen</p><h2>Echte Werte, keine Reichweitenversprechen.</h2>%s</section>' % s) if s else ''), html_, count=1)
    if not n: return landing
    mk = MARKET_NOTE + thumbs_block(names)
    return html_.replace('<section class="rl-section rl-inside">', mk + '<section class="rl-section rl-inside">', 1)
