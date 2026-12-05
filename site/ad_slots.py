"""Leere Anzeigenplaetze fuer das m.* Ads Studio (Auslieferung ueber lp.finanz-adjust.de).

Der Loader fuellt einen Platz nur, wenn eine aktive Kampagne laeuft - sonst bleibt
er unsichtbar (0 px, kein externer Inhalt). Grenzen (Philipps Zusagen):
- keine Anzeigen in/auf Kurstabellen-Seiten (Aktien, Maerkte, Krypto, Heatmap),
- keine Finanzprodukt-Werbung ohne Pruefung (Broker, Vergleiche, Rechner),
- keine Plaetze auf Rechts-/Service-Seiten.
"""

LOADER = '<script async src="https://lp.finanz-adjust.de/_ads/serve.js"></script>'


def slot(name):
    return '<div data-ad-slot="%s"></div>' % name


def with_inline_slot(body_html, after=3):
    """Inline-Platz nach dem n-ten Absatz; bei kuerzeren Texten unveraendert."""
    if isinstance(body_html, list):  # defekt gespeicherte Artikeldaten (Zeichenliste) reparieren
        body_html = ''.join(str(c) for c in body_html)
    parts = body_html.split('</p>')
    if len(parts) > after:
        return '</p>'.join(parts[:after]) + '</p>' + slot('inline') + '</p>'.join(parts[after:])
    return body_html
