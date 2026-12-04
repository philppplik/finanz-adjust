"""FA digital product: an ungated workbook with an independent opt-in path."""
import base64
from html import escape
from pathlib import Path

ROUTE = '/etf-kostencheck/'
PDF = '/downloads/fa-funnel-etf-kostencheck.pdf'
SCENARIO = '/rechner/etf-kosten/?capital=10000&payment=0&rate=5&years=10&feeA=0.2&feeB=0.6'
TITLE = 'ETF-Kostencheck: kostenloses Arbeitsblatt als PDF | finanz adjust'
DESC = ('Zwei ETF-Angebote nachvollziehbar vergleichen: drei Kostenspuren, ein Rechenbeispiel '
        'und ein ausfüllbares A/B-Arbeitsblatt. Kostenlos und ohne Anmeldung.')

CARD_TEXT = (
    ('01 / FINDEN', 'Wo stehen die Kosten?', 'Basisinformationsblatt, Preisverzeichnis und Ordervorschau: Welche Zahl beantwortet welche Frage?'),
    ('02 / RECHNEN', 'Was macht der Unterschied?', 'Ein vereinfachtes Zehnjahresmodell zeigt, wie sich zwei laufende Kostensätze bei gleichem Startbetrag auswirken.'),
    ('03 / EINTRAGEN', 'Sind A und B vergleichbar?', 'Zwei Angebote nebeneinander eintragen, Quellen notieren und offene Fragen markieren. Digital ausfüllbar oder zum Ausdrucken.'),
)


def landing(pdf=PDF, prefix=''):
    cards = ''.join(f'<article class="fk-card"><small>{num}</small><h3>{headline}</h3><p>{copy}</p></article>'
                    for num, headline, copy in CARD_TEXT)
    return f'''<div class="fack">
  <section class="fk-hero" aria-labelledby="fk-title">
    <div><p class="fk-tag"><span class="fk-dot" aria-hidden="true"></span> FA Arbeitsblatt 01 · ETF-Kosten</p>
      <h1 id="fk-title">Zwei ETFs. <span>Ein fairer Kostencheck.</span></h1>
      <p class="fk-lede">Vergleiche, was du für den Fonds, deinen Broker und die Ausführung zahlst. Mit einem Rechenbeispiel, klaren Quellen und Platz für zwei Angebote.</p>
      <div class="fk-actions"><a class="fk-button" href="{pdf}" download="FA-ETF-Kostencheck.pdf">Arbeitsblatt herunterladen <span aria-hidden="true">↓</span></a><a class="fk-link" href="#arbeitsblatt">Was ist drin?</a></div>
      <span class="fk-trust">Gratis · 4 Seiten · PDF · Ohne E-Mail oder Konto</span>
    </div>
    <figure class="fk-art" role="img" aria-label="Illustration des FA-Arbeitsblatts. Eine vereinfachte Beispielrechnung steht im PDF.">
      <div class="fk-book" aria-hidden="true"><div>finanz adjust <span> / 01</span></div><div class="fk-book-title">ETF-<span>Kostencheck</span></div>
        <svg viewBox="0 0 180 85" aria-hidden="true" focusable="false"><path d="M1 73H179M1 40H179M1 7H179" stroke="#b3c9f0" stroke-dasharray="3 5" fill="none"/><path d="M8 70C45 63 68 56 94 43S144 18 174 8" fill="none" stroke="#2158bc" stroke-width="4" stroke-linecap="round"/><path d="M8 70C41 65 64 59 94 51S144 36 174 29" fill="none" stroke="#648cc4" stroke-width="3" stroke-linecap="round"/></svg>
        <div>Modell · Quellen · A/B</div>
      </div>
      <div class="fk-note" aria-hidden="true"><small>Rechenbeispiel</small><b>0,4 %-Pkt.</b><span>Unterschied bei laufenden Kosten</span></div>
    </figure>
  </section>
  <section class="fk-contents" id="arbeitsblatt" aria-labelledby="fk-contents">
    <p class="fk-tag">Drei Aufgaben und Quellenhinweise</p>
    <h2 id="fk-contents">Aus Prozenten werden Euro.</h2>
    <div class="fk-grid">{cards}</div>
    <p style="margin-top:14px"><a class="fk-link" href="{escape(prefix + SCENARIO)}">Beispiel im ETF-Kostenrechner öffnen →</a></p>
  </section>
  <section class="fk-briefing" aria-labelledby="fk-briefing">
    <div><p class="fk-tag">Optional · unabhängig vom Download</p><h2 id="fk-briefing">Lieber einmal pro Woche einordnen?</h2>
      <p>Im kostenlosen FA-Wochenbriefing bekommst du wichtige Marktbewegungen und die FA-Lesetipps zusammengefasst. Das Arbeitsblatt bleibt auch ohne Anmeldung frei.</p></div>
    <a class="fk-link" href="{prefix}/newsletter/">Wochenbriefing ansehen →</a>
  </section>
  <p class="fk-legal">Ein Lernwerkzeug, keine Anlageempfehlung oder Renditeprognose. <a href="{prefix}/risikohinweis/">Risikohinweis</a> · <a href="{prefix}/impressum/">Impressum</a> · <a href="{prefix}/datenschutz/">Datenschutz</a></p>
</div>'''


def build_fa_funnel(page, urls, out, base):
    src = Path(__file__).resolve().parent
    target = Path(out)
    css = (src / 'fa-funnel.css').read_text(encoding='utf-8')
    f = target / PDF.lstrip('/')
    data = base64.b64decode((src / 'fa-funnel-etf-kostencheck.b64').read_bytes().strip(), validate=True)
    if not data.startswith(b'%PDF-') or len(data) < 4000:
        raise ValueError('FA ETF-Kostencheck PDF is missing or invalid')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data)
    schema = [{
        '@context': 'https://schema.org', '@type': 'WebPage',
        'url': base.rstrip('/') + ROUTE, 'name': TITLE, 'description': DESC, 'inLanguage': 'de-DE',
    }]
    body = '<style>' + css + '</style>' + landing()
    urls.append(page(ROUTE, TITLE, DESC, body, ld=schema, act='/wissen/',
                     crumbs=[('/wissen/', 'Wissen'), (ROUTE, 'ETF-Kostencheck')]))
