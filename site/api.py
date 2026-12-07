#!/usr/bin/env python3
"""finanz adjust Partner-API v1 (statische JSON-Dateien zur Build-Zeit) + Einbettungs-Widget.
Schreibt <out>/api/v1/{articles,articles-no-overview,latest}.json, <out>/api/index.html (Doku),
<out>/embed-rss-feed/index.html (Einbau-Doku) und <out>/embed-rss-feed/de/index.html (Widget).
Gleiche Konventionen wie Intelligenz Welt und KI Fachblatt.
Format v1 eingefroren: Änderungen nur als /api/v2 mit Vorankündigung. Stdlib only."""
import os, json, datetime
from base64 import b64encode
from html import escape

SITE = 'finanz adjust'
IDP = 'fa'
FIELDS = ['id', 'title', 'url', 'published', 'updated', 'category', 'kind', 'summary', 'image', 'source']
EMBED_PATH = '/embed-rss-feed/'
FEED = '/feed.xml'

WIDGET_STYLE = """
:root{color-scheme:light dark;--bg:#fff;--fg:#1d1a16;--mut:#5d5648;--line:#e6dfd2;--accent:#0a5c46}
@media(prefers-color-scheme:dark){:root{--bg:#17140f;--fg:#f5efe4;--mut:#c9bfa9;--line:#453d2d;--accent:#7fd6bc}}
*{box-sizing:border-box}body{margin:0;padding:16px 18px;font:14px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg)}
header{display:flex;align-items:center;gap:10px}header img{width:32px;height:32px;flex:none}h1{font-size:19px;margin:0 0 2px;letter-spacing:-.02em}a{color:inherit;text-underline-offset:.19em;overflow-wrap:anywhere}
a:hover,a:focus-visible{color:var(--accent)}p{margin:0}ul{list-style:none;padding:0;margin:10px 0 0}
li{padding:10px 0;border-top:1px solid var(--line)}li a{font-weight:620}.meta{font-size:12px;color:var(--mut);margin-top:3px}
"""

def is_overview(a):
    return (a.get('section') or '').lower().replace('ü', 'ue') == 'ueberblick'

def entry(a, base, pubdate, mdate):
    s = a['slug']
    return {
        'id': '%s:%s' % (IDP, s),
        'title': a['title'],
        'url': '%s/artikel/%s/' % (base, s),
        'published': pubdate(a),
        'updated': mdate(a),
        'category': a.get('section', ''),
        'kind': 'ueberblick' if is_overview(a) else 'artikel',
        'summary': a.get('description', ''),
        'image': base + a['image'] if a.get('image') else '',
        'source': SITE,
    }

def payload(arts, now, base, pubdate, mdate):
    return {'version': '1', 'site': SITE, 'base': base,
            'generated_at': now.isoformat(timespec='seconds'),
            'count': len(arts), 'articles': [entry(a, base, pubdate, mdate) for a in arts]}

def check(p):
    # Frozen-contract self-test: a violation here fails the build.
    for k in ('version', 'site', 'base', 'generated_at', 'count', 'articles'):
        assert k in p, 'payload missing %s' % k
    assert p['count'] == len(p['articles'])
    for e in p['articles']:
        assert list(e.keys()) == FIELDS, 'fields changed: %s' % list(e.keys())
        assert e['id'].startswith(IDP + ':') and e['kind'] in ('artikel', 'ueberblick')
        assert e['url'].startswith('https://') and e['source'] == SITE
        assert e['image'] == '' or e['image'].startswith('https://')
    return p

def snippet(base):
    return ('<iframe src="%s%sde/"\n' % (base, EMBED_PATH) +
            '  title="Finanznachrichten von finanz adjust"\n'
            '  loading="lazy" referrerpolicy="no-referrer"\n'
            '  sandbox="allow-popups allow-popups-to-escape-sandbox"\n'
            '  style="width: 100%; height: 430px; border: 0;">\n</iframe>')

def write_widget(out, arts, base, pubdate):
    logo = b64encode(open(os.path.join(out, 'logo.svg'), 'rb').read()).decode('ascii')
    items = []
    for a in arts[:5]:
        dt = datetime.datetime.fromisoformat(pubdate(a)).date()
        items.append('<li><a href="%s/artikel/%s/" target="_blank" rel="noopener noreferrer">%s</a>'
                     '<p class="meta">%s · <time datetime="%s">%s</time></p></li>'
                     % (base, escape(a['slug']), escape(a['title']), SITE,
                        dt.isoformat(), dt.strftime('%d.%m.%Y')))
    if not items:
        items.append('<li>Derzeit keine Einträge</li>')
    page = ('<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="robots" content="noindex,follow"><meta name="referrer" content="no-referrer">'
            """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">"""
            '<title>Finanznachrichten von finanz adjust</title><style>%s</style></head><body><main><header>'
            '<img src="data:image/svg+xml;base64,%s" alt="" width="32" height="32"><div><h1>Finanznachrichten von finanz adjust</h1>'
            '<p class="meta"><a href="%s%s" target="_blank" rel="noopener noreferrer">RSS (DE)</a></p></div></header><ul>'
            % (WIDGET_STYLE, logo, base, FEED)
            + ''.join(items) + '</ul></main></body></html>')
    d = os.path.join(out, 'embed-rss-feed', 'de')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)

def api_docs_inner(base):
    rows = ''.join('<tr><td><code>%s</code></td><td>%s</td></tr>' % r for r in [
        ('id', 'Stabile Kennung des Artikels (Format <code>fa:slug</code>). Ändert sich nie, auch nicht bei einer neuen URL.'),
        ('title', 'Titel des Artikels.'),
        ('url', 'Kanonische Adresse des Artikels.'),
        ('published', 'Erstveröffentlichung (ISO 8601 mit Zeitzone).'),
        ('updated', 'Letzte inhaltliche Änderung (ISO 8601).'),
        ('category', 'Rubrik-Schlüssel (z. B. <code>einordnung</code>, <code>markt</code>, <code>ueberblick</code>).'),
        ('kind', '<code>artikel</code> oder <code>ueberblick</code> (Nachrichten-Überblick).'),
        ('summary', 'Kurzbeschreibung des Artikels.'),
        ('image', 'Absolute Adresse des Titelbilds (leer, wenn keins gesetzt).'),
        ('source', 'Immer <code>finanz adjust</code>.'),
    ])
    return ('<div class="art"><h1>Partner-API (JSON)</h1>'
            '<p>Die Artikel von finanz adjust stehen Partnern als stabile, statische JSON-Dateien zur Verfügung. '
            'Die Dateien werden bei jedem Site-Build neu erzeugt und sind öffentlich abrufbar, ein API-Schlüssel ist nicht nötig. Serverseitiger Abruf (CMS, Reader, Backend) funktioniert ohne Weiteres; für direkte Browser-Fetches von fremden Webseiten wird derzeit kein CORS-Header gesendet — dafür steht das <a href="/embed-rss-feed/">Einbettungs-Widget</a> bereit.</p>'
            '<h2>Endpunkte (Version 1, eingefroren)</h2><ul>'
            '<li><code><a href="/api/v1/articles.json">/api/v1/articles.json</a></code> - alle Artikel, neueste zuerst.</li>'
            '<li><code><a href="/api/v1/articles-no-overview.json">/api/v1/articles-no-overview.json</a></code> - ohne die Nachrichten-Überblicke (serverseitig ausgeschlossen).</li>'
            '<li><code><a href="/api/v1/latest.json">/api/v1/latest.json</a></code> - die fünf neuesten Artikel ohne Überblicke, als Dauer-Adresse für "aktuellste Beiträge".</li></ul>'
            '<h2>Felder je Artikel</h2><table><tbody>%s</tbody></table>'
            '<h2>Artikel-Seiten maschinenlesbar finden</h2><p>Jede Seite verweist im <code>head</code> mit einem <code>link</code>-Element (<code>rel="alternate"</code>, <code>type="application/json"</code>) auf die JSON-Liste.</p>'
            '<h2>Stabilitätszusage</h2><p>Version 1 ist eingefroren: Felder, Endpunkte und Formate bleiben unverändert erreichbar. Änderungen erscheinen nur als neue Version unter <code>/api/v2/</code> und werden vorab auf dieser Seite angekündigt; bisherige URLs bleiben bestehen.</p>'
            '<h2>Nutzung</h2><p>Bitte Titel und Quellenangabe "finanz adjust" mit Link zum Originalartikel beibehalten. Die API ist keine Lizenz zur unveränderten Vollübernahme von Texten oder Bildern. Alternativ stehen der <a href="/feed.xml">RSS-Feed</a> und das <a href="/embed-rss-feed/">Einbettungs-Widget</a> zur Verfügung. Die gleiche Schnittstelle bieten die Schwesterprojekte <a href="https://intelligenz-welt.de/api/">Intelligenz Welt</a> und <a href="https://kifachblatt.de/api/">KI Fachblatt</a> an.</p></div>') % rows

def embed_docs_inner(base):
    return ('<div class="art"><h1>RSS-Feed einbetten</h1>'
            '<p>Binde die aktuellen Finanznachrichten von finanz adjust in deine Website ein.</p>'
            '<h2>Feed-Adresse für Reader und CMS</h2>'
            '<p><a href="%s"><code>%s%s</code></a></p>'
            '<p>Kopiere die XML-Adresse in deinen RSS-Reader oder in ein RSS- bzw. Feed-Modul deines CMS. Die XML-Adresse liefert Daten, aber kein fertiges Design. Behalte beim Anzeigen den Link zur Originalquelle und die Quellenangabe bei. Der Feed ist keine pauschale Lizenz zur Übernahme ganzer Beiträge oder Bilder.</p>'
            '<h2>Widget per HTML einbauen</h2>'
            '<p>Kopiere den Code in einen HTML-Block. Das Widget zeigt bis zu fünf Einträge mit Links. Passe die Höhe nach Bedarf an. Wenn dein CMS iframes blockiert, nutze stattdessen sein RSS-Modul oder verlinke den Feed. Falls deine Website eine Content Security Policy verwendet, muss sie <code>%s</code> in <code>frame-src</code> zulassen.</p>'
            '<pre tabindex="0"><code>%s</code></pre>'
            '<p>Das Widget kommt ohne Skripte und Tracking aus. Beim Einbetten lädt der Browser trotzdem eine Seite von finanz adjust; wenn du das vermeiden willst, binde stattdessen einen normalen Link ein.</p>'
            '<p><a href="%sde/">Widget öffnen</a></p></div>'
            % (FEED, base, FEED, base, escape(snippet(base)), EMBED_PATH))

def build(arts, page, out, base, pubdate, mdate):
    now = datetime.datetime.now(datetime.timezone.utc).astimezone()
    d = os.path.join(out, 'api', 'v1')
    os.makedirs(d, exist_ok=True)
    noov = [a for a in arts if not is_overview(a)]
    for name, pl in (('articles', payload(arts, now, base, pubdate, mdate)),
                     ('articles-no-overview', payload(noov, now, base, pubdate, mdate)),
                     ('latest', payload(noov[:5], now, base, pubdate, mdate))):
        with open(os.path.join(d, name + '.json'), 'w', encoding='utf-8') as f:
            json.dump(check(pl), f, ensure_ascii=False, indent=1)
            f.write('\n')
    page('/api/', 'Partner-API (JSON) | finanz adjust',
         'Stabile JSON-Schnittstelle der Artikel von finanz adjust für Partner: /api/v1/articles.json, ohne Überblicke und die fünf neuesten. Version 1 eingefroren.',
         api_docs_inner(base), crumbs=[('/api/', 'API')])
    page(EMBED_PATH, 'RSS-Feed einbetten | finanz adjust',
         'Finanznachrichten von finanz adjust einbetten: RSS-Feed-Adresse für Reader und CMS plus skriptfreies iframe-Widget.',
         embed_docs_inner(base), crumbs=[(EMBED_PATH, 'Einbetten')])
    write_widget(out, noov, base, pubdate)
    print('api: %d Artikel, %d ohne Ueberblick; Widget und Doku geschrieben' % (len(arts), len(noov)))
