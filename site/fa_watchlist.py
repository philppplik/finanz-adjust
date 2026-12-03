"""Static markup for the locally saved FA stock watchlist."""
import json
from html import escape as e

PATH = '/watchlist/'
SCRIPT = '<script src="/fa-watchlist.js" defer></script>'
MARK = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M6 4.5a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v15l-6-4-6 4z"/></svg>')


def button(stock, *, full=False):
    """Keep the accessible toggle name stable as aria-pressed changes."""
    name = e(stock['name'], quote=True)
    label = '<span>Merken</span>' if full else ''
    return ('<button type="button" class="fa-watch-toggle%s" hidden data-fa-watch-toggle="%s" data-fa-watch-name="%s" '
            'aria-pressed="false" aria-label="%s merken" title="%s merken">%s%s</button>') % (
                ' fa-watch-toggle-full' if full else '', e(stock['slug'], quote=True), name, name, name, MARK, label)


def messages():
    return ('<p class="fa-watch-warning" data-fa-watch-warning hidden>Diese Liste lässt sich gerade nicht dauerhaft speichern. '
            'Änderungen bleiben nur bis zum nächsten Laden dieser Seite erhalten.</p>'
            '<p class="fa-watch-sr" role="status" aria-live="polite" aria-atomic="true" data-fa-watch-status></p>')


def actions(stock=None):
    text = 'Meine Watchlist' if stock is None else 'Zur Watchlist'
    return ('<div class="fa-watch-actions">'+(button(stock, full=True) if stock else '')+
            '<a href="'+PATH+'">'+text+' <span aria-hidden="true">→</span></a></div>'+messages())


def build_watchlist(page, urls, stocks):
    # No quotes, user data or third-party assets: the list is assembled from
    # the same static company metadata already available in the stock directory.
    catalog = {s['slug']: [s['name'], s['ticker'], s['exchange']] for s in stocks}
    encoded = json.dumps(catalog, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    body = ('<link rel="stylesheet" href="/stocks.css">'+SCRIPT+
            '<main class="stock-wrap fa-watch-page">'
            '<div class="fa-watch-hero"><span class="fa-watch-eyebrow">'+MARK+' FA WERKZEUGE</span>'
            '<h1>Meine Watchlist</h1><p>Die Aktien, die dich interessieren, an einem Ort. Öffne eine Aktie für den zuletzt '
            'verfügbaren Kurs, den Datenstand und passende Artikel.</p>'
            '<span class="fa-watch-badge">Ohne Konto · Nur in diesem Browser</span></div>'
            '<section aria-labelledby="fa-watch-title" class="fa-watch-panel"><div class="fa-watch-head">'
            '<h2 id="fa-watch-title">Gespeicherte Aktien</h2><span data-fa-watch-count hidden></span>'
            '<a href="/aktien/" class="fa-watch-add">Aktien suchen <span aria-hidden="true">→</span></a></div>'
            '<div class="fa-watch-empty" data-fa-watch-empty hidden>'+MARK+
            '<h3>Noch keine Aktien gespeichert</h3><p>Suche eine Aktie und tippe auf das Lesezeichen neben ihrem Namen. '
            'Sie erscheint dann hier.</p><a href="/aktien/" data-fa-watch-first>Aktienverzeichnis öffnen</a></div>'
            '<ul data-fa-watch-list class="fa-watch-list" aria-label="Gespeicherte Aktien" hidden></ul>'
            '<noscript><p>Zum Merken von Aktien brauchst du JavaScript. Das <a href="/aktien/">Aktienverzeichnis</a> bleibt nutzbar.</p></noscript>'
            + messages() + '</section><p class="fa-watch-note">FA sendet deine Auswahl nicht an einen Server und synchronisiert sie nicht. '
            'Wenn du Browserdaten löschst oder das Gerät wechselst, fehlt die Liste dort.</p>'
            '<script type="application/json" id="fa-watch-catalog">'+encoded+'</script></main>')
    urls.append(page(PATH, 'Meine Watchlist: Aktien lokal merken | finanz adjust',
                     'Aktien merken und ihre FA-Seiten wiederfinden. Ohne Konto, nur in diesem Browser gespeichert.',
                     body, act='/maerkte/', crumbs=[('/maerkte/', 'Märkte'), (PATH, 'Meine Watchlist')]))
