"""The public FA entry points. Quotes are snapshots, not editorial explanations."""
from html import escape as e
import re
from urllib.parse import quote

CSS = '<link rel="stylesheet" href="/fa-home.css">'

# Decorative vector aurora: no shader runtime, raster or external request.
AURORA = '''<svg class="fah-aurora" viewBox="0 0 760 500" preserveAspectRatio="none" aria-hidden="true" focusable="false">
<defs>
  <linearGradient id="fa-aurora-ink" x1="0%" y1="31%" x2="100%" y2="62%">
    <stop stop-color="#65dcff"/><stop offset=".27" stop-color="#03b7f4"/>
    <stop offset=".51" stop-color="#1166ff"/><stop offset=".72" stop-color="#087dfa"/><stop offset="1" stop-color="#18d5fb"/>
  </linearGradient>
  <radialGradient id="fa-aurora-foam">
    <stop stop-color="#a1f2ff" stop-opacity=".85"/><stop offset="1" stop-color="#02c4ff" stop-opacity="0"/>
  </radialGradient>
  <filter id="fa-aurora-soft" x="-14%" y="-20%" width="128%" height="140%" color-interpolation-filters="sRGB">
    <feGaussianBlur stdDeviation="17"/>
  </filter>
</defs>
<g filter="url(#fa-aurora-soft)">
  <path fill="url(#fa-aurora-ink)" d="M66 188C72 117 123 61 199 73C227 79 250 105 273 103C298 101 332 37 404 43C471 48 484 94 517 93C551 91 580 52 635 56C694 60 714 112 716 167C719 215 678 239 687 284C696 339 697 381 650 415C592 457 538 431 504 432C476 433 442 470 389 467C339 465 319 435 284 430C245 425 213 456 160 440C102 424 92 390 88 346C84 300 48 284 48 239C48 217 59 203 66 188Z"/>
  <ellipse cx="149" cy="301" rx="155" ry="155" fill="url(#fa-aurora-foam)"/>
  <ellipse cx="650" cy="135" rx="123" ry="110" fill="url(#fa-aurora-foam)"/>
</g></svg>'''

def _a(url, label, cls=''):
    return '<a href="%s"%s>%s</a>' % (e(url, quote=True), (' class="%s"' % cls) if cls else '', e(label))

def _unique_editions(articles, adate):
    result, dates = [], set()
    for a in articles:
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', a.get('slug','')):
            continue
        dt = adate(a)
        if dt.date() in dates:
            continue
        dates.add(dt.date())
        result.append((a, dt))
        if len(result) == 3:
            break
    return result

def render(articles, adate, indexes, label, number, pct, href, *, campaign=False, watchlist=False):
    """Render a concise front door with real article and quote records."""
    picks = _unique_editions(articles, adate)
    hero_cta = _a('#marktbriefing','Marktüberblick lesen','fah-button fah-primary')
    rows = []
    for q in indexes[:3]:
        change = q.get('pct')
        absolute = number(q['price'])
        tag = 'up' if change > 0 else 'dn' if change < 0 else 'mut'
        rows.append('<a class="fah-quote" href="%s"><span class="fah-qt"><b>%s</b><small>%s</small></span><span class="fah-qv"><b>%s</b><small class="%s">%s %%</small></span></a>' % (
            e(href(q),quote=True),e(q['name']),label(q),e(absolute),tag,e(pct(change))))
    quotes = ''.join(rows) or '<p class="fah-muted">Gerade keine Kursdaten verfügbar.</p>'
    lead = []
    for i,(a, dt) in enumerate(picks,1):
        lead.append('<li><a href="/artikel/%s/"><span class="fah-count" aria-hidden="true">%02d</span><span><time datetime="%s">%s</time><strong>%s</strong></span><span class="fah-arrow-icon" aria-hidden="true"></span></a></li>' % (
            quote(a['slug']),i,e(dt.date().isoformat()),dt.strftime('%d.%m.%Y'),e(a['title'])))
    articles_markup = '<ol class="fah-editions">%s</ol>' % ''.join(lead) if lead else '<p class="fah-muted">Weitere Einordnungen folgen. Im Archiv findest du die bisher erschienenen Artikel.</p>'
    watch = _a('/watchlist/','Meine Watchlist','fah-link')+'<span aria-hidden="true"> · </span>' if watchlist else ''
    campaign_markup = '''<div><h2>ETF-Kosten selbst prüfen.</h2><p>Ein Arbeitsblatt für klare Fragen zu Produktkosten, Sparplangebühr und Spread.</p><a class="fah-button fah-secondary" href="/etf-kostencheck/">Kostencheck öffnen</a></div>''' if campaign else '''<div><h2>Der Marktüberblick als PDF.</h2><p>Indizes, Aktien, Devisen und Schlagzeilen für später. Ohne Anmeldung.</p><a class="fah-button fah-secondary" href="/berichte/">Berichte ansehen</a></div>'''
    return CSS + '''<div class="fah">
<section class="fah-hero" aria-labelledby="fah-title"><div class="fah-lead">
<h1 id="fah-title">Versteh, was die Märkte bewegt.</h1>
<p>Marktbewegungen mit Quellen einordnen. Sparrate, ETF-Kosten und Rendite mit eigenen Zahlen durchrechnen. Ohne Anmeldung.</p>
<div class="fah-actions">'''+hero_cta+'''<a href="/rechner/" class="fah-button fah-secondary">Finanzrechner öffnen <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
</div><div class="fah-market-stage">'''+AURORA+'''<aside class="fah-terminal" aria-label="Letzte verfügbare Indexstände">
<h2>Die wichtigsten Indizes</h2>'''+quotes+'''
<div class="fah-terminal-end"><span>Kurszeit je Index · Werte in Punkten</span><a href="/maerkte/">Alle Märkte <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
</aside></div></section>
<section class="fah-section" id="marktbriefing" aria-labelledby="fah-news">
<div class="fah-section-title"><div><h2 id="fah-news">Das Marktbriefing.</h2></div><a class="fah-link" href="/artikel/">Alle Einordnungen <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
<p class="fah-muted">Die jüngste verfügbare Ausgabe der FA Redaktion und frühere Briefings. Ursachen sind nicht immer eindeutig; die Artikel verlinken die Quellen.</p>'''+articles_markup+'''</section>
<section class="fah-section" aria-labelledby="fah-tools"><div class="fah-section-title"><div><h2 id="fah-tools">Was willst du herausfinden?</h2></div><a class="fah-link" href="/wissen/">Finanzwissen <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
<div class="fah-tools">
<a href="/rechner/sparplan/"><span class="fah-tool-mark" aria-hidden="true">+</span><h3>Was kann aus meiner Sparrate werden?</h3><span>Sparplan mit eigenen Annahmen berechnen <span class="fah-arrow-icon" aria-hidden="true"></span></span></a>
<a href="/rechner/etf-kosten/"><span class="fah-tool-mark" aria-hidden="true">%</span><h3>Was machen ETF-Kosten auf Dauer aus?</h3><span>Zwei Kostenquoten durchrechnen <span class="fah-arrow-icon" aria-hidden="true"></span></span></a>
<a href="/vergleiche/depot/"><span class="fah-tool-mark" aria-hidden="true">↔</span><h3>Was kostet mein Depot pro Jahr?</h3><span>Deinen Handelsstil vergleichen <span class="fah-arrow-icon" aria-hidden="true"></span></span></a></div></section>
<section class="fah-section fah-find" aria-label="Aktien finden"><div><h2>Welcher Wert interessiert dich?</h2><p>Im FA-Verzeichnis nach Name, Kürzel oder ISIN suchen.</p></div>
<div><form action="/aktien/" method="get" role="search"><label class="fah-visually-hidden" for="fah-ticker">Name, Ticker oder ISIN</label><input id="fah-ticker" type="search" name="q" placeholder="z. B. Apple oder AAPL"><button type="submit" class="fah-button fah-secondary">Suchen</button></form>
<p>'''+watch+'''<a class="fah-link" href="/aktien/">Zum Aktienverzeichnis</a></p></div></section>
<section class="fah-section fah-follow" aria-label="Berichte und Newsletter">'''+campaign_markup+'''
<div><h2>Der Wochenrückblick per E-Mail.</h2><p>Die Marktbewegungen und Einordnungen der Woche, kompakt zusammengefasst. Freiwillig, kostenlos und jederzeit abbestellbar.</p><a class="fah-button fah-primary" href="/newsletter/">Wochenbriefing ansehen</a><p><a class="fah-link" href="/berichte/">Tagesbericht als PDF, ohne E-Mail</a></p></div>
</section></div>'''

def news_path(n):
    return '/nachrichten/' if n == 1 else '/nachrichten/seite-%d/' % n

def archive_body(page_num, count, entries, cards_html):
    n = len(entries)
    p = max(1, (count + 59) // 60)
    links = []
    if page_num > 1:
        links.append(_a(news_path(page_num-1),'← Neuere Meldungen','fah-button fah-secondary'))
    if page_num < p:
        links.append(_a(news_path(page_num+1),'Ältere Meldungen →','fah-button fah-secondary'))
    info = '<nav class="fah-archive-nav" aria-label="Nachrichtenseiten"><span>Seite %d von %d</span>%s</nav>' % (page_num,p,''.join(links))
    return CSS + ('<div class="w"><div class="news-intro"><div>'
        '<h1>Was die Märkte bewegt.</h1><p>Börsen- und Wirtschaftsmeldungen externer Quellen. Die Originalbeiträge sind direkt verlinkt; bei Quelleninfos führt der Link dort weiter.</p></div>'
        '<div class="news-count"><b>%d</b> Meldungen auf dieser Seite</div></div>%s%s'
        '<p class="news-disclosure">Quellen-Icons sind lokal gespeichert. Grafische Quellenkarten sind keine Artikelfotos. Fremde Vorschaubilder erscheinen nur mit dokumentierter Nutzungsfreigabe. <a href="/quellen/">Mehr zu den Quellen</a></p></div>') % (n,cards_html,info)
