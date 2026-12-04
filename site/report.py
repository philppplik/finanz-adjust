# PDF-Tagesbericht (A4, helles Theme, druckfreundlich). Wird von build.py aufgerufen.
# Aufbau: 1 Titel+Kurse | 2 Märkte | 3 Letzte 6 Artikel | 4 Schlagzeilen | letzte Seite: Impressum & Redaktionsschluss
import base64, html, re
from zoneinfo import ZoneInfo
import report_visuals as V
import quote_time as QT
import fa_snapshot as FS

DAYS = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag']

CSS = '''
@page{size:A4;margin:22mm 15mm 18mm;
 @top-left{content:"finanzadjust";box-sizing:border-box;width:90mm;padding-left:6.5mm;text-align:left;vertical-align:middle;border-bottom:.35pt solid #c7d4e5;background-image:url("data:image/svg+xml;base64,%(logo)s");background-repeat:no-repeat;background-size:4mm 5.3mm;background-position:left center;print-color-adjust:exact;color:#0b2a55;font:700 11pt/1.2 "Helvetica Neue",Helvetica,Arial,sans-serif}
 @top-right{content:"Ausgabe Nr. %(issue)s · %(date)s";box-sizing:border-box;width:90mm;text-align:right;vertical-align:middle;border-bottom:.35pt solid #c7d4e5;color:#465675;font:8.5pt/1.2 "Helvetica Neue",Helvetica,Arial,sans-serif}
 @bottom-left{content:"© %(year)s, finanzadjust Media Group";box-sizing:border-box;width:90mm;text-align:left;vertical-align:middle;border-top:.35pt solid #c7d4e5;color:#465675;font:8pt/1.2 "Helvetica Neue",Helvetica,Arial,sans-serif}
 @bottom-right{content:"Seite " counter(page) " von " counter(pages);box-sizing:border-box;width:90mm;text-align:right;vertical-align:middle;border-top:.35pt solid #c7d4e5;color:#465675;font:8pt/1.2 "Helvetica Neue",Helvetica,Arial,sans-serif}}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:9.6pt/1.5 "Helvetica Neue",Helvetica,Arial,"Liberation Sans",sans-serif;color:#1a1d29}
a{color:#1A6ACD;text-decoration:none}
.pg{break-after:page}.pg:last-child{break-after:auto}
.cover{background:linear-gradient(120deg,#0b3a7a 0%%,#1458a9 67%%,#1677bd 100%%);color:#fff;padding:9mm 10mm 8mm;margin:4mm 0 7mm;border-radius:4mm;break-inside:avoid}
.cover h1{margin:2mm 0 2mm;font-size:27pt;line-height:1.1;letter-spacing:-.02em}
.cover p{margin:0;font-size:10.5pt;color:#dcecff}
.wrap{padding:0}
.cover .cover-kicker{font-size:8pt;font-weight:700;letter-spacing:.13em;text-transform:uppercase;color:#fff}
.last{break-inside:avoid}
.kpis{display:flex;gap:4mm;margin:0 0 6mm}
.kpi{flex:1;border:1px solid #dfe3ee;border-radius:4px;padding:3mm 3.5mm;background:#f7f9fd}
.kpi .n{font-size:8pt;color:#6b7080;text-transform:uppercase;letter-spacing:.05em}
.kpi .p{font-size:16pt;font-weight:700;margin:1px 0}
.kpi .c{font-size:9.5pt;font-weight:700}
h2{font-size:12.5pt;margin:6mm 0 2.5mm;padding-bottom:1.5mm;border-bottom:2px solid #0086F5;color:#0b2a55;break-after:avoid}
h2 small{font-size:8.5pt;font-weight:400;color:#6b7080;margin-left:6px}
table{width:100%%;border-collapse:collapse;break-inside:auto}tr{break-inside:avoid}
th{font-size:8pt;color:#6b7080;font-weight:600;text-transform:uppercase;letter-spacing:.04em;padding:4px 6px;text-align:right;border-bottom:1px solid #cfd5e4}
td{padding:4.5px 6px;text-align:right;border-bottom:1px solid #eceff6;font-variant-numeric:tabular-nums}
th:first-child,td:first-child{text-align:left}td:first-child{font-weight:600}
tbody tr:nth-child(even) td{background:#f9fafd}
.up{color:#0b8a5e}.dn{color:#c62828}.mut{color:#6b7080}
.two{display:flex;gap:6mm}.two>div{flex:1;min-width:0}
.cohort-meta{font-size:9pt;color:#49546b;margin:0 0 3mm}
.cohort-movers th,.cohort-movers td{text-align:left}
.cohort-movers th:last-child,.cohort-movers td:last-child{text-align:right}
.cohort-movers .rank-time{display:block;color:#546176;font-size:7.6pt;font-weight:400}
.cohort .two{margin:2mm 0 4mm}
.cohort .sub{margin:1mm 0 1.5mm}
.cohort .foot{margin:2mm 0;color:#546176}
.fx{display:flex;flex-wrap:wrap;gap:3mm;margin-top:1mm}.fx span{border:1px solid #dfe3ee;background:#f7f9fd;border-radius:20px;padding:2px 10px;font-size:9pt}
.art{border:1px solid #dfe3ee;border-radius:4px;padding:3.2mm 4mm;margin-bottom:3.2mm;break-inside:avoid}
.art .m{font-size:8pt;color:#6b7080;text-transform:uppercase;letter-spacing:.05em}
.art .t{font-size:11.5pt;font-weight:700;color:#0b2a55;margin:1px 0 2px;line-height:1.3}
.art .d{font-size:9.3pt;color:#3a3f52}
.art .u{font-size:8pt;color:#1A6ACD;margin-top:2px;word-break:break-all}
.nw{list-style:none;margin:0;padding:0}.nw li{padding:5px 0;border-bottom:1px solid #eceff6;break-inside:avoid}
.nw .s{font-size:8pt;color:#6b7080;display:block}
.note{background:#f1f6fd;border:1px solid #cfe0f7;border-radius:4px;padding:3mm 4mm;font-size:9pt;color:#2b3350;margin:3mm 0}
.last h3{font-size:10pt;margin:4.5mm 0 1mm;color:#0b2a55}
.last p{margin:0 0 1.5mm;font-size:9.2pt}
.imp{display:flex;gap:6mm}.imp>div{flex:1}
.foot{margin-top:5mm;font-size:8pt;color:#6b7080}
'''
CSS += V.CSS.replace('%','%%')


SRCURLS = {'Twelve Data': 'https://twelvedata.com', 'Yahoo Finance': 'https://finance.yahoo.com', 'CoinGecko': 'https://www.coingecko.com'}


def build(Q, ARTS, fx, N, NOW, num, sg, cls, esc, srcs_plain, LOGO, adate):
    def srclink(name):
        url = next((u for k, u in SRCURLS.items() if k in name), None)
        return '<a href="%s">%s</a>' % (esc(url), esc(name)) if url else esc(name)
    srcs_html = ', '.join(srclink(x) for x in srcs_plain.split(', '))
    # Daily issue IDs use the publication's Berlin calendar day, not a fictional sequence.
    berlin = ZoneInfo('Europe/Berlin')
    edition = NOW.astimezone(berlin) if NOW.tzinfo else NOW.replace(tzinfo=berlin)
    day = DAYS[edition.weekday()] + ', ' + edition.strftime('%d.%m.%Y')
    stamp = edition.strftime('%d.%m.%Y, %H:%M Uhr (%Z)')
    issue = 'FA-' + edition.strftime('%Y%m%d')
    icon = re.sub(r'<svg[^>]*>', '<svg viewBox="0 0 98 129" xmlns="http://www.w3.org/2000/svg">', LOGO, count=1)

    logo_b64 = base64.b64encode(icon.encode("utf-8")).decode("ascii")

    def rows(L, cur=True):
        return ''.join('<tr><td>%s</td><td>%s</td><td class="%s">%s</td><td class="%s">%s %%</td><td class="spc">%s</td></tr>' % (
            esc(q['name']) + '<small class="mut" style="display:block;font-weight:400">' + esc(FS.quote_label(q, NOW)) + '</small>', num(q['price']), cls(q['chg']), sg(q['chg']), cls(q['pct']), sg(q['pct']), V.spark(q.get('hist'))) for q in L)

    def tbl(L, first='Titel'):
        if not L:
            return '<p class="mut">Aktuell keine Daten verfügbar.</p>'
        return '<table><thead><tr><th>%s</th><th>Stand</th><th>Änderung</th><th>in %%</th><th>Verlauf</th></tr></thead><tbody>%s</tbody></table>' % (first, rows(L))

    idx = [q for q in Q if q['grp'] == 'Index']
    other = [q for q in Q if q['grp'] in ('Rohstoff', 'FX', 'Krypto')]
    stocks = V.universe(Q)
    cohorts = FS.mover_cohorts(stocks, NOW)
    kp = ''.join('<div class="kpi"><div class="n">%s</div><div class="p">%s</div><div class="c %s">%s %%</div>%s</div>' % (
        esc(q['name']) + '<small class="mut" style="display:block;font-weight:400">' + esc(FS.quote_label(q, NOW)) + '</small>', num(q['price']), cls(q['pct']), sg(q['pct']), V.spark(q.get('hist'), 120, 30)) for q in idx[:4])
    fxs = ''.join('<span>EUR/%s <b>%s</b></span>' % (k, num(fx[k], 4)) for k in ('USD', 'GBP', 'CHF', 'JPY', 'CNY') if k in fx) \
        or '<span class="mut">Aktuell nicht verfügbar</span>'

    arts = ''
    for a in ARTS[:6]:
        d = a.get('description') or re.sub(r'<[^>]+>', ' ', a.get('body', ''))[:200]
        d = re.sub(r'\s+', ' ', html.unescape(d)).strip()
        if len(d) > 230:
            d = d[:227].rsplit(' ', 1)[0] + '…'
        arts += '<div class="art"><div class="m">%s · %s</div><div class="t">%s</div><div class="d">%s</div><div class="u"><a href="https://finanz-adjust.de/artikel/%s/">finanz-adjust.de/artikel/%s/</a></div></div>' % (
            esc(a.get('section', 'Artikel')), adate(a).strftime('%d.%m.%Y'), esc(a['title']), esc(d), esc(a['slug']), esc(a['slug']))
    if not arts:
        arts = '<p class="mut">Die ersten Artikel der FA Redaktion erscheinen in Kürze.</p>'

    news = V.news_rows(N, 22)

    page1 = '''<div class="pg"><div class="cover"><p class="cover-kicker">Marktdaten &amp; Redaktion</p>
<h1>Tagesbericht</h1><p>%s · Märkte, Artikel und Schlagzeilen im Überblick · FA Redaktion</p></div>
<div class="wrap"><div class="kpis">%s</div>
<h2>Indizes <small>%s</small></h2>%s
<h2>Devisen <small>EZB-Referenzkurse</small></h2><div class="fx">%s</div>
<div class="note"><b>Hinweis:</b> Dieser Bericht dient ausschließlich der Information und ist keine Anlageberatung, Anlageempfehlung oder Kauf- bzw. Verkaufsempfehlung.</div></div></div>''' % (
        esc(day), kp, esc(QT.summary(idx)), tbl(idx, 'Index'), fxs)

    def ranking_table(values, empty):
        if not values:
            return '<p class="mut">%s</p>' % esc(empty)
        cells = ''.join(
            '<tr><td>%s<span class="rank-time">%s</span></td><td class="%s">%s %%</td></tr>' %
            (esc(q['name']), esc(FS.quote_label(q, NOW)), cls(q['pct']), sg(q['pct']))
            for q in values)
        return ('<table class="cohort-movers"><thead><tr><th scope="col">Titel</th>'
                '<th scope="col">Änderung</th></tr></thead><tbody>%s</tbody></table>') % cells

    methodology = ('Verglichen werden nur Kurse desselben Handelsplatzes, Anbieters und derselben Währung '
                   'am lokalen Börsendatum. Maximal 90 Minuten Abstand zur jüngsten verfügbaren Kurszeit '
                   'am jeweiligen Handelsplatz. Keine Echtzeitdaten.')
    market_link = '<a href="https://finanz-adjust.de/maerkte/">Marktübersicht auf finanz-adjust.de</a>'
    pages = []
    for cohort in cohorts:
        ranked = sorted(cohort.rows, key=lambda q: (-q['pct'], q['sym']))
        winners = [q for q in ranked if q['pct'] > 0][:3]
        losers = [q for q in reversed(ranked) if q['pct'] < 0][:3]
        # Cap the visual per venue for print. Select alphabetically, then order
        # only within this comparable sample; breadth still covers the cohort.
        tiles = sorted(cohort.rows, key=lambda q: q['sym'])[:24]
        tile_label = (' · Auszug: %d nach Kürzel ausgewählte Titel' % len(tiles)) if len(tiles) < len(cohort.rows) else ''
        pages.append(
            '<div class="pg cohort"><h2>Aktien: %s</h2><p class="cohort-meta">%s</p>%s'
            '<div class="two"><div><h3 class="sub up">Stärkste Anstiege der Gruppe</h3>%s</div>'
            '<div><h3 class="sub dn">Stärkste Rückgänge der Gruppe</h3>%s</div></div>'
            '<h3 class="sub">Heatmap%s</h3>%s'
            '<div class="note">%s <b>Die Gruppe bildet nicht den gesamten Markt ab.</b> %s.</div></div>' %
            (esc(cohort.exchange), esc(cohort.label()), V.breadth(cohort.rows),
             ranking_table(winners, 'Kein Anstieg in dieser Gruppe.'),
             ranking_table(losers, 'Kein Rückgang in dieser Gruppe.'),
             esc(tile_label), V.heatmap(tiles, sg, big=len(tiles) > 16), esc(methodology), market_link))
    if not pages:
        pages.append('<div class="pg"><h2>Aktien nach Handelsplatz</h2>'
                     '<div class="note">Für diesen Redaktionsstand liegen keine ausreichend '
                     'vergleichbaren Aktienkurse vor. Daher zeigen wir keine Rangliste. %s %s.</div>'
                     '<h2>Rohstoffe, Devisen und Krypto</h2>%s</div>' %
                     (esc(methodology), market_link, tbl(other, 'Wert')))
    else:
        pages.append('<div class="pg"><h2>Rohstoffe, Devisen und Krypto</h2>%s'
                     '<p class="foot">Kursstände mit abweichenden Handelszeiten; keine gemeinsame Rangliste.</p></div>' %
                     tbl(other, 'Wert'))
    page2 = ''.join(pages)

    page3 = '<div class="pg"><h2>Die letzten 6 Artikel der FA Redaktion</h2>%s<p class="foot">Alle Artikel mit Quellenangaben auf <a href="https://finanz-adjust.de/artikel/">finanz-adjust.de/artikel/</a></p></div>' % arts

    page4 = '<div class="pg"><h2>Aktuelle Schlagzeilen <small>nur Überschriften, Rechte bei den Quellen</small></h2>%s<ul class="nw">%s</ul><p class="foot">Quellenzeichen (Favicons) dienen nur der Kennzeichnung der verlinkten Quelle; Rechte liegen bei den jeweiligen Anbietern.</p></div>' % (V.source_strip(N), news or '<li class="mut">Aktuell keine Schlagzeilen.</li>')

    last = '''<div class="pg last"><h2>Impressum &amp; Redaktionsschluss</h2>
<div class="imp"><div><h3>Herausgeber und Anbieter (§ 5 DDG)</h3><p>Philipp Paulik<br>Mozartstraße 1<br>53819 Neunkirchen-Seelscheid<br>Nordrhein-Westfalen</p>
<h3>Kontakt</h3><p><a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a><br><a href="https://finanz-adjust.de/impressum/">finanz-adjust.de/impressum/</a></p></div>
<div><h3>Inhaltlich verantwortlich (§ 18 Abs. 2 MStV)</h3><p>Philipp Paulik<br>Mozartstraße 1<br>53819 Neunkirchen-Seelscheid</p>
<h3>Redaktion</h3><p>Die Inhalte erscheinen unter der Redaktionsbezeichnung „FA Redaktion“.</p></div></div>
<h3>Redaktionsschluss und Ausgabenstand</h3><p>Ausgabe Nr. %s · Stand der automatischen Zusammenstellung: %s. Die angegebene Uhrzeit ist keine Kurszeit und keine Zusage, dass alle bis dahin erschienenen Meldungen enthalten sind. Soweit vorhanden, steht die Kurszeit am jeweiligen Wert.</p>
<h3>Hinweis zu KI</h3><p>Die Inhalte werden mit Unterstützung von KI erstellt. Artikel enthalten Quellenangaben zum Quellenabgleich. Fehler können nicht ausgeschlossen werden.</p>
<h3>Risikohinweis</h3><p>Alle Inhalte dienen ausschließlich der Information und sind keine Anlageberatung, Anlageempfehlung oder Kauf- bzw. Verkaufsempfehlung. Der Handel mit Finanzinstrumenten ist mit Verlustrisiken bis zum Totalverlust verbunden. Vergangene Wertentwicklung ist kein verlässlicher Indikator für künftige Ergebnisse.</p>
<h3>Datenquellen</h3><p>Kursdaten: %s (ggf. verzögert, ohne Gewähr). Wechselkurse: <a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.de.html">Europäische Zentralbank</a> (Referenzkurse). Schlagzeilen: FinanzNachrichten, Destatis, EZB und über GDELT gefundene Originalquellen (Kennzeichnung und Link bei jeder Meldung).</p>
<h3>Haftung</h3><p>Fremde Inhalte stammen von den genannten Quellen. Für Inhalte verlinkter Seiten ist der jeweilige Anbieter verantwortlich.</p>
<h3>Korrekturen und weitere Angaben</h3><p>Fehlerhinweise bitte an die Redaktion, mit Ausgabenummer und Seite. <a href="https://finanz-adjust.de/korrekturen/">Korrekturhinweise</a> · <a href="https://finanz-adjust.de/quellen/">Quellen und Methodik</a> · <a href="https://finanz-adjust.de/impressum/">Online-Impressum</a></p></div>''' % (
        esc(issue), esc(stamp), srcs_html)

    return '<!doctype html><html lang="de"><head><meta charset="utf-8"><title>finanz adjust Tagesbericht %s</title><style>%s</style></head><body>%s%s%s%s%s</body></html>' % (
        esc(day), CSS % {'date': edition.strftime('%d.%m.%Y'), 'year': edition.year, 'issue': issue, 'logo': logo_b64}, page1, page2, page3, page4, last)
