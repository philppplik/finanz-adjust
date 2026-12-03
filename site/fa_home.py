"""The public FA entry points. Quotes are snapshots, not editorial explanations."""
from html import escape as e
import re
from urllib.parse import quote

CSS = '<link rel="stylesheet" href="/fa-home.css">'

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
    campaign_markup = '''<div><span class="fah-eyebrow">Gratis zum Mitnehmen</span><h2>ETF-Kosten selbst prüfen.</h2><p>Ein Arbeitsblatt für klare Fragen zu Produktkosten, Sparplangebühr und Spread.</p><a class="fah-button fah-secondary" href="/etf-kostencheck/">Kostencheck öffnen</a></div>''' if campaign else '''<div><span class="fah-eyebrow">Gratis zum Mitnehmen</span><h2>Der Marktüberblick als PDF.</h2><p>Indizes, Aktien, Devisen und Schlagzeilen für später. Ohne Anmeldung.</p><a class="fah-button fah-secondary" href="/berichte/">Berichte ansehen</a></div>'''
    return CSS + '''<div class="fah">
<section class="fah-hero" aria-labelledby="fah-title"><div class="fah-lead">
<span class="fah-eyebrow"><span class="fah-dot" aria-hidden="true"></span>FINANZ ADJUST · MÄRKTE, WISSEN &amp; RECHNER</span>
<h1 id="fah-title">Versteh, was die<br class="fah-break"> Märkte bewegt.</h1>
<p>Was ist an der Börse passiert? Was bedeuten Sparrate, Kosten und Rendite für dein Rechenbeispiel? Bei FA findest du beides: Markt-Einordnungen mit Quellen und Finanzrechner ohne Anmeldung.</p>
<div class="fah-actions">'''+hero_cta+'''<a href="/rechner/" class="fah-button fah-secondary">Finanzrechner öffnen <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
<div class="fah-proof"><a href="/quellen/">Datenquellen ansehen</a><span aria-hidden="true">·</span><a href="/redaktion/">So arbeitet FA</a><span aria-hidden="true">·</span><a href="/risikohinweis/">Keine Anlageberatung</a></div></div>
<aside class="fah-terminal" aria-label="Letzte verfügbare Indexstände">
<div class="fah-terminal-top"><span class="fah-eyebrow">MARKTÜBERSICHT</span><span class="fah-badge">Kein Echtzeitfeed</span></div>
<h2>Die wichtigsten Indizes</h2>'''+quotes+'''
<div class="fah-terminal-end"><span>Kurszeit je Index · Werte in Punkten</span><a href="/maerkte/">Alle Märkte <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
</aside></section>
<section class="fah-section" id="marktbriefing" aria-labelledby="fah-news">
<div class="fah-section-title"><div><span class="fah-eyebrow">01 / EINORDNEN</span><h2 id="fah-news">Das Marktbriefing.</h2></div><a class="fah-link" href="/artikel/">Alle Einordnungen <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
<p class="fah-muted">Die jüngste verfügbare Ausgabe der FA Redaktion und frühere Briefings. Ursachen sind nicht immer eindeutig; die Artikel verlinken die Quellen.</p>'''+articles_markup+'''</section>
<section class="fah-section" aria-labelledby="fah-tools"><div class="fah-section-title"><div><span class="fah-eyebrow">02 / SELBST NACHRECHNEN</span><h2 id="fah-tools">Was willst du herausfinden?</h2></div><a class="fah-link" href="/wissen/">Finanzwissen <span class="fah-arrow-icon" aria-hidden="true"></span></a></div>
<div class="fah-tools">
<a href="/rechner/sparplan/"><span class="fah-tool-mark" aria-hidden="true">+</span><h3>Was kann aus meiner Sparrate werden?</h3><span>Sparplan mit eigenen Annahmen berechnen <span class="fah-arrow-icon" aria-hidden="true"></span></span></a>
<a href="/rechner/etf-kosten/"><span class="fah-tool-mark" aria-hidden="true">%</span><h3>Was machen ETF-Kosten auf Dauer aus?</h3><span>Zwei Kostenquoten durchrechnen <span class="fah-arrow-icon" aria-hidden="true"></span></span></a>
<a href="/vergleiche/depot/"><span class="fah-tool-mark" aria-hidden="true">↔</span><h3>Was kostet mein Depot pro Jahr?</h3><span>Deinen Handelsstil vergleichen <span class="fah-arrow-icon" aria-hidden="true"></span></span></a></div></section>
<section class="fah-section fah-find" aria-label="Aktien finden"><div><span class="fah-eyebrow">03 / AKTIEN FINDEN</span><h2>Welcher Wert interessiert dich?</h2><p>Im FA-Verzeichnis nach Name, Kürzel oder ISIN suchen.</p></div>
<div><form action="/aktien/" method="get" role="search"><label class="fah-visually-hidden" for="fah-ticker">Name, Ticker oder ISIN</label><input id="fah-ticker" type="search" name="q" placeholder="z. B. Apple oder AAPL"><button type="submit" class="fah-button fah-secondary">Suchen</button></form>
<p>'''+watch+'''<a class="fah-link" href="/aktien/">Zum Aktienverzeichnis</a></p></div></section>
<section class="fah-section fah-follow" aria-label="Berichte und Newsletter">'''+campaign_markup+'''
<div><span class="fah-eyebrow">FÜR SPÄTER</span><h2>Der Wochenrückblick per E-Mail.</h2><p>Die Marktbewegungen und Einordnungen der Woche, kompakt zusammengefasst. Freiwillig, kostenlos und jederzeit abbestellbar.</p><a class="fah-button fah-primary" href="/newsletter/">Wochenbriefing ansehen</a><p><a class="fah-link" href="/berichte/">Tagesbericht als PDF, ohne E-Mail</a></p></div>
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
    return CSS + ('<div class="w"><div class="news-intro"><div><span class="news-kicker">Nachrichten · Quellen im Blick</span>'
        '<h1>Was die Märkte bewegt.</h1><p>Börsen- und Wirtschaftsmeldungen externer Quellen. Die Originalbeiträge sind direkt verlinkt; bei Quelleninfos führt der Link dort weiter.</p></div>'
        '<div class="news-count"><b>%d</b> Meldungen auf dieser Seite</div></div>%s%s'
        '<p class="news-disclosure">Quellen-Icons sind lokal gespeichert. Grafische Quellenkarten sind keine Artikelfotos. Fremde Vorschaubilder erscheinen nur mit dokumentierter Nutzungsfreigabe. <a href="/quellen/">Mehr zu den Quellen</a></p></div>') % (n,cards_html,info)
