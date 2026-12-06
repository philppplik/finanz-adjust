"""Börsenwert-Klassen (Größenklassen) und Umfirmierungen.

Statische Seiten aus site/market_caps.json (einmaliger Abruf mit Quelle und
Datum je Datensatz) und den Stammdaten aus site/stocks.json. Keine Schätzungen,
keine Live-Abfrage, keine Anlageempfehlung.
"""
import json
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).resolve().parent

CLASSES = [
    ('mega-caps', 'Mega Caps', 'über 200 Mrd. USD', 200e9, None,
     'Die größten börsennotierten Unternehmen, häufig Weltmarktführer mit sehr liquider Aktie.'),
    ('large-caps', 'Large Caps', '10 bis 200 Mrd. USD', 10e9, 200e9,
     'Etablierte Großunternehmen, etwa die klassischen Index-Schwergewichte.'),
    ('mid-caps', 'Mid Caps', '2 bis 10 Mrd. USD', 2e9, 10e9,
     'Mittelgroße Unternehmen: oft national bekannt, mit spürbar geringerem Handelsvolumen.'),
    ('small-caps', 'Small Caps', '300 Mio. bis 2 Mrd. USD', 300e6, 2e9,
     'Kleine Unternehmen, deren Aktien meist deutlich weniger gehandelt werden.'),
    ('micro-caps', 'Micro Caps', 'unter 300 Mio. USD', None, 300e6,
     'Sehr kleine Börsenunternehmen mit teilweise sehr dünnem Handel.'),
]

DISCLAIMER = ('Keine Anlageberatung. Größenklassen sind eine Einordnung, keine Empfehlung.')


def fmt(cap):
    if cap >= 1e12:
        return ('%.2f' % (cap / 1e12)).replace('.', ',') + ' Bio. USD'
    if cap >= 1e9:
        return ('%.1f' % (cap / 1e9)).replace('.', ',') + ' Mrd. USD'
    return ('%.0f' % (cap / 1e6)).replace('.', ',') + ' Mio. USD'


def pct(x):
    return ('+' if x >= 0 else '') + ('%.2f' % x).replace('.', ',') + ' %'


def classify(cap):
    for key, name, label, lo, hi, desc in CLASSES:
        if (lo is None or cap >= lo) and (hi is None or cap < hi):
            return key
    return 'micro-caps'


def load():
    stocks = json.loads((ROOT / 'stocks.json').read_text())
    caps = json.loads((ROOT / 'market_caps.json').read_text())
    qp = ROOT.parent / 'data' / 'stock-quotes.json'
    quotes = json.loads(qp.read_text()) if qp.exists() else {}
    return stocks, caps, quotes


def srcline(caps):
    return ('<p class="stock-note">Börsenwerte: <a href="%s" target="_blank" rel="noopener">%s</a>, '
            'abgerufen am %s. Alle Werte in US-Dollar, wie von der Quelle ausgewiesen; '
            'die Quelle rechnet Fremdwährungen selbst um. Einmaliger Datenstand, keine Live-Werte.</p>'
            % (e(caps['source_url'], quote=True), e(caps['source']), e(caps['retrieved'])))


SORTJS = '''<script>(function(){var t=document.getElementById('gk-t');if(!t)return;var th=t.querySelectorAll('th[data-s]'),tb=t.tBodies[0],dir=1;
th.forEach(function(h,i){h.addEventListener('click',function(){dir=this.dataset.d==='1'?-1:1;this.dataset.d=dir;
var rows=Array.prototype.slice.call(tb.rows);rows.sort(function(a,b){var av=a.cells[i].dataset.v||a.cells[i].textContent,bv=b.cells[i].dataset.v||b.cells[i].textContent;
var an=parseFloat(av),bn=parseFloat(bv);if(!isNaN(an)&&!isNaN(bn))return(an-bn)*dir;return av.localeCompare(bv,'de')*dir});
rows.forEach(function(r){tb.appendChild(r)})})})})();</script>'''


def class_table(rows, quotes):
    tr = []
    for s, cap, href in rows:
        q = quotes.get(s['slug']) or {}
        pc = q.get('percent_change')
        change = ('<td data-v="%.4f">%s</td>' % (pc, pct(pc))) if isinstance(pc, (int, float)) else '<td data-v="-9999">k. A.</td>'
        tr.append('<tr><td><a href="/aktien/%s/">%s</a></td><td>%s</td><td>%s</td>'
                  '<td data-v="%d"><a href="%s" target="_blank" rel="noopener">%s</a></td>%s</tr>'
                  % (s['slug'], e(s['name']), e(s['ticker']), e(s['exchange']), cap, e(href, quote=True), fmt(cap), change))
    return ('<div class="tw"><table id="gk-t"><tr><th data-s>Name</th><th data-s>Ticker</th><th data-s>Börse</th>'
            '<th data-s>Börsenwert</th><th data-s>Tagesveränderung</th></tr>' + ''.join(tr) + '</table></div>'
            '<p class="stock-note">Spalten per Klick auf die Überschrift sortierbar. Tagesveränderung aus dem '
            'FA-Kurscache des letzten Seitenaufbaus; Kurszeit und Quelle stehen auf der jeweiligen Aktienseite. '
            '„k. A.“ heißt: kein verwertbarer Kurs im Cache.</p>' + SORTJS)


def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q,
                            'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


def faq_html(items):
    return '<section class="stock-panel"><h2>Häufige Fragen</h2>' + ''.join(
        '<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in items) + '</section>'


def build_groessenklassen(page, urls, out, base):
    stocks, caps, quotes = load()
    entries = caps['entries']
    by_slug = {s['slug']: s for s in stocks}
    buckets = {key: [] for key, *_ in CLASSES}
    for s in stocks:
        ent = entries.get(s['slug'])
        if not ent:
            continue
        buckets[classify(ent['cap'])].append((s, ent['cap'], ent['href']))
    for key in buckets:
        buckets[key].sort(key=lambda r: -r[1])

    crumbs_base = [('/aktien/', 'Aktien'), ('/aktien/groessenklassen/', 'Größenklassen')]

    # ---------- Übersicht ----------
    total = sum(len(b) for b in buckets.values())
    maxn = max((len(b) for b in buckets.values()), default=1)
    cards = []
    for key, name, label, lo, hi, desc in CLASSES:
        rows = buckets[key]
        n = len(rows)
        if not n:
            cards.append('<div class="gk-card"><h3>%s</h3><p class="gk-range">%s</p>'
                         '<p>Im FA-Verzeichnis derzeit kein Titel dieser Klasse.</p></div>' % (e(name), e(label)))
            continue
        ssum = sum(r[1] for r in rows)
        w = max(6, round(100 * n / maxn))
        top = ''.join(
            '<li><a href="/aktien/%s/">%s%s</a><span>%s</span></li>'
            % (s['slug'],
               ('<img class="stock-logo" src="/stock-logos/%s" alt="" width="20" height="20"> ' % e(s['logo'], quote=True)) if s.get('logo') else '',
               e(s['name']), fmt(cap))
            for s, cap, href in rows[:5])
        cards.append('<div class="gk-card"><h3><a href="/aktien/groessenklassen/%s/">%s</a></h3>'
                     '<p class="gk-range">%s</p><div class="gk-bar" role="img" aria-label="%d Titel in dieser Klasse">'
                     '<span style="width:%d%%"></span></div><p><strong>%d Titel</strong> · zusammen %s</p>'
                     '<ol class="gk-top">%s</ol></div>'
                     % (key, e(name), e(label), n, w, n, fmt(ssum), top))
    expl = ('<div class="pg"><h1>Börsenwert-Klassen: Mega, Large, Mid und Small Caps im Überblick</h1>'
            '<p>Die Marktkapitalisierung, auch Börsenwert genannt, ist der Preis, den die Börse einem Unternehmen '
            'insgesamt beimisst: Kurs der Aktie mal Anzahl der ausstehenden Aktien. Sie verändert sich mit jedem '
            'Handelstag. Anleger und Redaktionen teilen Unternehmen danach in Größenklassen ein, weil die Größe '
            'mit typischen Eigenschaften verbunden ist. Aktien sehr großer Unternehmen werden meist häufig gehandelt, '
            'Kurssprünge fallen tendenziell kleiner aus, und größere Orders sind leichter auszuführen. Bei kleinen '
            'Unternehmen ist das Angebot an handelbaren Stücken oft dünner; Kurse reagieren empfindlicher, und der '
            'Verkauf größerer Positionen kann länger dauern. Die Klassengrenzen sind Konvention, kein Gesetz: Diese '
            'Seiten nutzen Schwellen, wie sie am US-Markt üblich sind, und weisen die Werte einheitlich in US-Dollar '
            'aus. Die Einteilung ersetzt weder einen Blick auf Geschäftsmodell, Bilanz oder Risiken, noch ist sie '
            'eine Empfehlung. Sie hilft beim Sortieren eines großen Verzeichnisses, mehr nicht.</p></div>')
    deftab = ('<div class="tw"><table><tr><th>Klasse</th><th>Börsenwert (eigene Definition)</th><th>Titel im Verzeichnis</th></tr>'
              + ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>'
                        % (('<a href="/aktien/groessenklassen/%s/">%s</a>' % (key, e(name))) if buckets[key] else e(name),
                           e(label), len(buckets[key]))
                        for key, name, label, lo, hi, desc in CLASSES) + '</table></div>')
    links = ('<aside class="stock-info"><h2>Weiter einordnen</h2><p>Tagesbewegungen zeigt die '
             '<a href="/heatmap/">Aktien-Heatmap</a>, Rechenbeispiele die <a href="/rechner/">Finanzrechner</a>, '
             'den Begriff erklärt das Glossar: <a href="/glossar/marktkapitalisierung/">Marktkapitalisierung</a>. '
             'Namenswechsel stehen in der Übersicht <a href="/aktien/umfirmierungen/">Umfirmierungen</a>.</p></aside>')
    body = (expl + deftab + '<div class="gk-grid">' + ''.join(cards) + '</div>'
            '<p class="stock-note"><strong>%s</strong></p>' % e(DISCLAIMER) + srcline(caps) + links)
    lds = [faq_ld([
        ('Was bedeutet Marktkapitalisierung?',
         'Der Börsenwert eines Unternehmens: Kurs pro Aktie mal Anzahl der ausstehenden Aktien. Er verändert sich mit jedem Handelstag.'),
        ('Nach welchen Grenzen ordnet finanz adjust die Größenklassen ein?',
         'Mega über 200 Mrd. USD, Large 10 bis 200 Mrd., Mid 2 bis 10 Mrd., Small 300 Mio. bis 2 Mrd. und Micro unter 300 Mio. USD, nach üblicher Marktkonvention als eigene Definition.'),
        ('Ist eine Größenklasse eine Kaufempfehlung?',
         'Nein. Die Klasse ordnet nur der Größe nach ein. Sie ist keine Bewertung und keine Anlageberatung.')])]
    urls.append(page('/aktien/groessenklassen/',
                     'Börsenwert-Klassen: Mega, Large, Mid und Small Caps | finanz adjust',
                     'Die %d Aktien des FA-Verzeichnisses nach Börsenwert sortiert: Mega, Large, Mid und Small Caps mit Tabellen, Quelle und Datenstand.' % total,
                     body, lds, act='/aktien/', crumbs=crumbs_base))

    # ---------- Klassen-Seiten ----------
    for key, name, label, lo, hi, desc in CLASSES:
        rows = buckets[key]
        if not rows:
            continue
        path = '/aktien/groessenklassen/%s/' % key
        intro = ('<div class="pg"><h1>%s: Aktien mit Börsenwert %s</h1><p>%s %d der %d Titel des '
                 'FA-Verzeichnisses liegen in dieser Klasse. Grenzen und Datenstand stehen auf der '
                 '<a href="/aktien/groessenklassen/">Übersicht der Größenklassen</a>.</p></div>'
                 % (e(name), e(label), e(desc), len(rows), total))
        faq = [
            ('Was sind %s?' % name,
             'Aktien mit einem Börsenwert %s. Die Klasse beschreibt nur die Unternehmensgröße an der Börse, nicht die Qualität des Unternehmens.' % label),
            ('Wie viele %s enthält das FA-Verzeichnis?' % name,
             'Derzeit %d Titel, Datenstand %s. Das Verzeichnis enthält nicht alle börsennotierten Unternehmen.' % (len(rows), caps['retrieved'])),
            ('Ist die Einteilung in Größenklassen eine Anlageempfehlung?',
             'Nein. Die Klasse ist eine Einordnung nach Größe. Sie sagt nichts über Chancen oder Risiken eines einzelnen Titels aus und ist keine Anlageberatung.')]
        body = (intro + class_table(rows, quotes)
                + '<p class="stock-note"><strong>%s</strong></p>' % e(DISCLAIMER) + srcline(caps)
                + faq_html(faq)
                + '<aside class="stock-info"><p>Zurück zur <a href="/aktien/groessenklassen/">Übersicht aller Größenklassen</a> '
                  'oder zum <a href="/aktien/">Aktienverzeichnis</a>. Begriff: <a href="/glossar/marktkapitalisierung/">Marktkapitalisierung</a> im Glossar.</p></aside>')
        urls.append(page(path, '%s: Aktien mit Börsenwert %s | finanz adjust' % (name, label),
                         '%d %s im FA-Verzeichnis: sortierbare Tabelle mit Börsenwert, Quelle und Datenstand. Keine Anlageberatung.' % (len(rows), name),
                         body, [faq_ld(faq)], act='/aktien/', crumbs=crumbs_base + [(path, name)]))

    # ---------- Umfirmierungen ----------
    renames = json.loads((ROOT / 'umfirmierungen.json').read_text())
    tr = []
    for r in renames:
        s = by_slug.get(r['slug'])
        isin = (s or {}).get('isin') or r.get('isin', '')
        tr.append('<tr><td>%s</td><td><a href="/aktien/%s/">%s</a></td><td>%s%s</td><td>%s</td><td>%s</td>'
                  '<td><a href="%s" target="_blank" rel="noopener">Unternehmensmeldung</a></td></tr>'
                  % (e(r['old']), r['slug'], e(r['new']), e(r['ticker']),
                     ('<br><small>ISIN %s</small>' % e(isin)) if isin else '',
                     e(r['date']), e(r['reason']), e(r['source'], quote=True)))
    intro = ('<div class="pg"><h1>Umfirmierungen: Wenn Unternehmen ihren Namen ändern</h1>'
             '<p>Unternehmen ändern ihren Namen aus vielen Gründen: Ein neuer Markenauftritt soll eine andere '
             'Strategie sichtbar machen, ein Holding-Umbau ordnet Konzernstrukturen neu, oder ein früherer Name '
             'passt nicht mehr zum Geschäft. Für Anleger bleibt die Position im Depot dieselbe; bei einer reinen '
             'Namensänderung bleibt in der Regel auch die ISIN gleich. Bei strukturellen Umwandlungen kann sie sich '
             'ändern, wie der Umbau von Google zur Alphabet-Holding 2015 zeigt. Wer nach einem alten Namen oder '
             'Ticker sucht, findet die Titel im FA-Verzeichnis trotzdem: Die früheren Namen sind als Suchbegriffe '
             'hinterlegt. Diese Tabelle führt nur Namenswechsel mit Unternehmensbeleg und wird bei Bedarf ergänzt.</p></div>')
    tab = ('<div class="tw"><table><tr><th>Früher</th><th>Heute</th><th>Ticker / ISIN</th><th>Datum</th>'
           '<th>Kurzgrund</th><th>Quelle</th></tr>' + ''.join(tr) + '</table></div>')
    body = (intro + tab
            + '<p class="stock-note">Nur Einträge mit Beleg aus einer Unternehmensmeldung. Beschränkt auf die Aktien '
              'des FA-Verzeichnisses. %s</p>' % e(DISCLAIMER)
            + '<aside class="stock-info"><p>Übersicht nach Unternehmensgröße: <a href="/aktien/groessenklassen/">Börsenwert-Klassen</a>. '
              'Alle Titel: <a href="/aktien/">Aktienverzeichnis</a>.</p></aside>')
    urls.append(page('/aktien/umfirmierungen/',
                     'Umfirmierungen: neue Namen börsennotierter Unternehmen | finanz adjust',
                     'Namenswechsel im FA-Verzeichnis: alter und neuer Name, Ticker, ISIN, Datum und Unternehmensquelle je Eintrag.',
                     body, None, act='/aktien/', crumbs=[('/aktien/', 'Aktien'), ('/aktien/umfirmierungen/', 'Umfirmierungen')]))
