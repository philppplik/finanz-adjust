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


INLINE_NAMES = ('inline', 'inline2', 'inline3')


def with_inline_slot(body_html, after=3, every=4, names=INLINE_NAMES):
    """Mehrere Inline-Plaetze: nach dem 3., 7., 11. Absatz (after + every * n).

    Ein Platz entsteht nur, wenn danach noch mindestens zwei Absaetze folgen, damit
    kurze Texte nicht mit Anzeigen ueberladen werden. Kurze Artikel bleiben unveraendert.
    """
    if isinstance(body_html, list):  # defekt gespeicherte Artikeldaten (Zeichenliste) reparieren
        body_html = ''.join(str(c) for c in body_html)
    parts = body_html.split('</p>')
    out = []
    n = len(parts) - 1  # Anzahl Absatzenden
    marks = {after + every * i: names[i] for i in range(len(names)) if after + every * i <= n - 2}
    for idx, part in enumerate(parts):
        out.append(part)
        if idx < n:
            out.append('</p>')
            if (idx + 1) in marks:
                out.append(slot(marks[idx + 1]))
    return ''.join(out)
