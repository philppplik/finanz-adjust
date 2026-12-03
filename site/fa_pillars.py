"""Evergreen FA knowledge hub. Pure static HTML; no tracking or external embeds."""
from html import escape
from pathlib import Path
import math
import shutil

HUB = "/wissen/"
ETF = HUB + "etf-sparplan/"
DEPOT = HUB + "depotkosten/"
MARKETS = HUB + "maerkte-verstehen/"
CSS = '<link rel="stylesheet" href="/fa-pillars.css">'
PUBLISHED = "2026-12-03"
BAFIN = "https://bafin.de/DE/Verbraucher/GeldanlageWertpapiere/Grundregeln_der_Geldanlage/Grundregeln_der_Geldanlage_node.html"
DEST = "https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/_inhalt.html"
DAX = "https://deutsche-boerse.com/dbg-de/media/news-stories/explainers/DAX-Index-Benchmark-und-Barometer-f-r-den-deutschen-Aktienmarkt-148654"
SPREAD = "https://live.deutsche-boerse.com/wissen/lexikon/spread"
SPX = "https://www.spglobal.com/spdji/en/indices/equity/sp-500/"
NDX = "https://indexes.nasdaqomx.com/Index/Overview/ndx"
IXIC = "https://indexes.nasdaqomx.com/Index/Overview/COMP"
ECB = "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.de.html"

CARDS = {
    ETF: ("01", "Anlegen lernen", "ETF-Sparplan verstehen",
          "Was können 100 € im Monat über 20 Jahre ergeben? Rechenbeispiele, Kosten und Risiken nebeneinander."),
    DEPOT: ("02", "Kosten vergleichen", "Depotkosten verstehen",
            "Was kosten 1, 12 oder 48 Orders im Jahr? Drei Profile statt einer Bestenliste."),
    MARKETS: ("03", "Börse einordnen", "Märkte verstehen",
              "Was DAX, S&P 500 und Nasdaq wirklich anzeigen – und wann sich zwei Kurse nicht vergleichen lassen."),
}

def a(href, label, cls=""):
    return '<a href="' + escape(href, quote=True) + '"' + (
        ' class="' + escape(cls, quote=True) + '"' if cls else ""
    ) + ">" + escape(label) + "</a>"

def cards(paths):
    return '<div class="fak-cards">' + "".join(
        '<a class="fak-card" href="' + path + '"><span class="fak-num" aria-hidden="true">' + CARDS[path][0]
        + '</span><span class="fak-kicker">' + escape(CARDS[path][1]) + '</span><strong>'
        + escape(CARDS[path][2]) + '</strong><span>' + escape(CARDS[path][3])
        + '</span><span class="fak-more">Zum Ratgeber <span aria-hidden="true">→</span></span></a>'
        for path in paths
    ) + '</div>'

def toc(items):
    return '<nav class="fak-toc" aria-label="Auf dieser Seite"><b>Auf dieser Seite</b><ul>' + "".join(
        '<li>' + a("#" + anchor, label) + '</li>' for anchor, label in items
    ) + '</ul></nav>'

def src(href):
    labels = {
        BAFIN: "BaFin: Grundregeln der Geldanlage und Kosten",
        DEST: "Destatis: Verbraucherpreisindex und Inflationsrate",
        DAX: "Deutsche Börse: DAX und Varianten",
        SPREAD: "Deutsche Börse: Geld-Brief-Spanne",
        SPX: "S&P Dow Jones Indices: S&P 500",
        NDX: "Nasdaq: Nasdaq-100 (NDX)",
        IXIC: "Nasdaq: Nasdaq Composite (COMP)",
        ECB: "Europäische Zentralbank: Euro-Referenzwechselkurse",
    }
    return a(href, labels[href])

def sources(hrefs):
    return ('<section class="fak-sources" aria-labelledby="fak-quellen"><h2 id="fak-quellen">Quellen und Redaktion</h2><ul>'
            + "".join('<li>' + src(h) + '</li>' for h in hrefs)
            + '</ul><p><a href="/redaktion/">FA Redaktion</a> · <a href="/transparenz/">Mit KI-Unterstützung erstellt</a>'
              ' · <a href="/korrekturen/">Fehler melden</a></p></section>')

def faq(items):
    return '<section aria-labelledby="fragen"><h2 id="fragen">Häufige Fragen</h2>' + "".join(
        '<details class="fak-faq"><summary>' + escape(q) + '</summary><p>' + escape(ans) + '</p></details>'
        for q, ans in items
    ) + '</section>'

def table(caption, heads, rows):
    return (f'<div class="fak-table"><table><caption>{escape(caption)}</caption><thead><tr>'
            + "".join('<th scope="col">' + escape(h) + '</th>' for h in heads)
            + '</tr></thead><tbody>'
            + "".join('<tr><th scope="row">' + escape(row[0]) + '</th>' + "".join(
                '<td>' + escape(x) + '</td>' for x in row[1:]) + '</tr>' for row in rows)
            + '</tbody></table></div>')

def model_end(rate, *, rate_month=100, years=20):
    """Effective annual rate distributed over 12 months; payments at month end."""
    m = math.expm1(math.log1p(rate / 100) / 12)
    months = years * 12
    return rate_month * (math.expm1(months * math.log1p(m)) / m if m else months)

def euros(value, decimals=0):
    return f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"

def scenario_url(rate):
    return f"/rechner/sparplan/?capital=0&payment=100&rate={rate}&years=20"

def hero(kicker, title, lead, actions="", art="", note=""):
    return ('<header class="fak-hero"><div><p class="fak-kicker">' + escape(kicker) + '</p>'
            '<h1>' + escape(title) + '</h1><p class="fak-lead">' + lead + '</p>'
            + (f'<div class="fak-actions">{actions}</div>' if actions else "")
            + (f'<p class="fak-meta">{note}</p>' if note else "")
            + '</div>' + art + '</header>')

def illustration(kicker, value, note):
    return (f'<aside class="fak-art"><p class="fak-kicker">{escape(kicker)}</p>'
            f'<strong>{escape(value)}</strong><p>{escape(note)}</p></aside>')

def intro_hub():
    return ('<main class="fak fak-hub" id="fa-wissen">'
            + hero("FA Wissen / Rechnen und verstehen", "Finanzwissen für deine nächste Frage.",
                   "Versteh, was Kurse und Gebühren bedeuten. Und rechne mit deinen eigenen Annahmen weiter – ohne Konto.",
                   a(ETF, "Mit dem ETF-Sparplan starten", "fak-primary") +
                   a("/rechner/", "Alle Rechner", "fak-secondary"),
                   illustration("Drei Fragen statt vierzig Menüpunkte", "Was willst du verstehen?",
                                "Anlegen, Kosten oder Märkte. Zu jedem Thema gibt es Beispiele und passende Werkzeuge."))
            + '<section aria-labelledby="fak-themen"><h2 id="fak-themen">Wähle deine Frage</h2>' + cards(CARDS)
            + '</section><section class="fak-callout"><div><p class="fak-kicker">Zum Vertiefen</p>'
              '<h2>Schritt für Schritt oder kurz nachschlagen</h2><p>Die Lernpfade führen dich durch ein Thema. '
              'Im Glossar findest du eine schnelle Definition, wenn dir ein einzelner Begriff fehlt.</p></div>'
              '<div class="fak-actions">' + a("/lernpfade/", "Lernpfade öffnen", "fak-secondary") +
              a("/glossar/", "Begriff nachschlagen", "fak-secondary") + '</div></section></main>')

BASIS = ('<a href="/redaktion/">FA Redaktion</a> · <a href="/transparenz/">Mit KI-Unterstützung erstellt</a> · '
         'Beispiele, keine Anlageberatung')

def etf():
    topics = (("beispiel", "100 € im Monat"), ("pruefen", "Was du vorab prüfst"),
              ("kosten", "Kosten und Kaufkraft"), ("fragen", "Häufige Fragen"))
    cases = (-2, 0, 4, 7)
    models = [(f"{r} %", euros(model_end(r)), euros(model_end(r) / 1.02**20)) for r in cases]
    return ('<main class="fak" id="fa-wissen">' +
            hero("FA Wissen / Anlegen lernen", "ETF-Sparplan verstehen",
                 "Ein ETF-Sparplan kauft in einem festen Rhythmus Anteile an einem börsengehandelten Fonds. "
                 "Du legst Sparrate und Zeitraum fest. Wie viel daraus wird, hängt von Wertentwicklung, Kosten und späterer Kaufkraft ab.",
                 a(scenario_url(4), "100-€-Beispiel im Rechner öffnen", "fak-primary") +
                 a("#pruefen", "Zur Checkliste", "fak-secondary"),
                 illustration("Beispiel / 20 Jahre / 0 % Rendite", "24.000 €",
                              "So viel zahlst du mit 100 € monatlich ein. Gewinn ist nicht garantiert; Verluste sind möglich."),
                 BASIS)
            + toc(topics)
            + '<div class="fak-flow"><section aria-labelledby="beispiel">'
              '<h2 id="beispiel">Was können 100 € im Monat ergeben?</h2>'
              '<p>Bei 100 € am Monatsende über 20 Jahre zahlst du 24.000 € ein. Die vier konstanten Renditen sind frei gewählte '
              'Rechenannahmen, keine Wahrscheinlichkeiten. Bei jährlich −2 % bleibt das Endvermögen im Modell unter den Einzahlungen.</p>'
            + table("Modellwerte bei 0 € Startkapital, gerundet auf volle Euro",
                    ("Rendite pro Jahr", "Endwert in 20 Jahren", "In heutiger Kaufkraft¹"), models)
            + '<p class="fak-note">¹ Modellhaft bei 2 % Inflation pro Jahr. Nicht die aktuelle deutsche Inflationsrate. '
              'Steuern, Fonds- und Handelskosten fehlen. Echte Kurse schwanken; besonders bei laufenden Einzahlungen kann die Reihenfolge '
              'guter und schlechter Jahre das Endergebnis verändern.</p>'
              '<details class="fak-faq"><summary>Wie rechnet FA?</summary>'
              '<p>Monatsrendite = (1 + Jahresrendite) hoch 1/12 minus 1. '
              'Pro Monat wächst erst das vorhandene Guthaben, dann kommt die Sparrate hinzu. '
              'Für die Kaufkraft teilt FA den Endwert durch 1,02 hoch 20.</p></details>'
              '<div class="fak-actions fak-scenarios">' + ''.join(a(scenario_url(r), f"{r} % durchspielen", "fak-secondary") for r in cases)
            + '</div></section><section aria-labelledby="pruefen"><h2 id="pruefen">Was prüfe ich vor einem Sparplan?</h2>'
              '<ol class="fak-steps"><li><strong>Ziel und Zeitraum.</strong> Wann wird das Geld voraussichtlich gebraucht? '
              'Ein Aktien-ETF kann ausgerechnet dann im Minus stehen.</li>'
              '<li><strong>Was steckt im Fonds?</strong> Schau auf Index, Regionen, Branchen und Gewichtung. Ein einzelner Themen-ETF ist nicht '
              'automatisch breit gestreut. Auch breite Streuung schützt nicht vor allgemeinen Marktverlusten.</li>'
              '<li><strong>Welche Kosten fallen an?</strong> Trenne laufende Fondskosten, Kosten der Sparplanausführung und ggf. Kosten beim Verkauf. '
              'Das Basisinformationsblatt des Fonds und das Preisverzeichnis des Brokers sind die passenden Ausgangspunkte.</li>'
              '<li><strong>Was passiert mit Erträgen?</strong> Ausschüttende Fonds zahlen Erträge aus; thesaurierende Fonds behalten sie zur Wiederanlage im Fonds. '
              'Welche Variante vorliegt, steht in den Fondsunterlagen.</li></ol>'
              '<p>Die <a href="/lernpfade/lp-fa-04-etf-einstieg/">ETF-Grundlagen im Lernpfad</a> und der <a href="/lernpfade/lp-fa-05-sparplan/">Sparplan-Lernpfad</a> '
              'helfen, diese Begriffe mit Beispielen zu verstehen.</p></section>'
              '<section aria-labelledby="kosten"><h2 id="kosten">Gebühren und Kaufkraft getrennt betrachten</h2>'
              '<p><b>Gebühren</b> verändern, wie viel investiert wird oder wie stark das Guthaben wächst. '
              'Die laufende Gesamtkostenquote (TER) ist eine Kennzahl für laufende Fondskosten, nicht die gesamte Belastung eines Sparplans. '
              'Ausführungsgebühr und Geld-Brief-Spanne können zusätzlich eine Rolle spielen. '
              'Wenn eine Modellrendite Kosten bereits enthält, zieh sie nicht ein zweites Mal ab.</p>'
              '<p><b>Inflation</b> mindert bei steigenden Preisen die Kaufkraft. Bei 4 % Modellrendite und 2 % Modellinflation entsprechen '
            + euros(model_end(4)) + ' später rechnerisch rund ' + euros(model_end(4)/1.02**20)
            + ' in heutiger Kaufkraft. Das ist keine Aussage darüber, wie sich Preise tatsächlich entwickeln.</p>'
              '<div class="fak-actions">' + a("/rechner/etf-kosten/", "Fondskosten vergleichen", "fak-secondary")
            + a("/rechner/inflation/", "Kaufkraft berechnen", "fak-secondary")
            + a(DEPOT, "Depot- und Orderkosten verstehen", "fak-secondary") + '</div></section>'
            + faq((
                ("Gibt es beim ETF-Sparplan eine feste Mindestrate?", "Nein. Anbieter und konkreter Sparplan bestimmen die Mindestbeträge und den Rhythmus. Schau in die aktuellen Konditionen."),
                ("Kann ich mit einem ETF-Sparplan Geld verlieren?", "Ja. Ein ETF kann an Wert verlieren. Regelmäßige Käufe verteilen Einstiegszeitpunkte, sie sichern aber keinen Gewinn."),
                ("Was ist der Unterschied zwischen Sparrate und Rendite?", "Die Sparrate zahlst du ein. Rendite beschreibt die Wertentwicklung einer Anlage im Verhältnis zum eingesetzten Kapital. Im Beispiel sind die Werte Annahmen, kein Versprechen."),
            )) + sources((BAFIN, DEST)) + '</div><section aria-labelledby="fak-naechstes"><h2 id="fak-naechstes">Passend dazu</h2>'
            + cards((DEPOT, MARKETS)) + '</section></main>')

def depot():
    topics = (("profile", "1, 12 oder 48 Orders"), ("bestandteile", "Was wirklich kostet"),
              ("preisblatt", "Was steht im Preisblatt?"), ("fragen", "Häufige Fragen"))
    rows = [(str(n), euros(n * 4.90, 2), euros(24 + n * 1.50, 2)) for n in (1, 12, 48)]
    return ('<main class="fak" id="fa-wissen">'
            + hero("FA Wissen / Kosten vergleichen", "Depotkosten verstehen",
                   "Was ein Depot kostet, hängt davon ab, wie du es nutzt: laufende Depotgebühr, Anzahl der Orders, Preis je Order "
                   "und gegebenenfalls Handelsplatz-, Fremdwährungs- oder Produktkosten. Ein kostenloses Depot ist nicht dasselbe wie kostenloser Handel.",
                   a("#profile", "Drei Beispiele vergleichen", "fak-primary") +
                   a("/vergleiche/depot/", "Zum Depotkostenrechner", "fak-secondary"),
                   illustration("Zwei erfundene Tarife", "1 / 12 / 48",
                                "Wie oft du handelst, kann den günstigeren Tarif im Modell wechseln lassen."),
                   BASIS)
            + toc(topics)
            + '<div class="fak-flow"><section aria-labelledby="profile"><h2 id="profile">Was kosten 1, 12 oder 48 Orders?</h2>'
              '<p>Fiktives Modell A: 0 € Depotgebühr + 4,90 € je Order. Modell B: 24 € im Jahr + 1,50 € je Order. '
              'Eine Order ist hier eine einzelne Ausführung; Kauf und Verkauf sind zwei Orders. Das sind keine echten Angebote.</p>'
            + table("Jährliche Modellkosten ohne weitere Entgelte", ("Orders pro Jahr", "Modell A", "Modell B"), rows)
            + '<p>In diesem Beispiel ist A bis zu 7 Orders günstiger, B ab 8. Das gilt nur für die zwei fiktiven Preisformeln, '
              'ohne Spread, Fremdkosten, Währungsumrechnung und Steuern. Eine andere Ordergröße kann je nach Preisformel das Ergebnis verändern.</p>'
              '<div class="fak-actions">' + a("/vergleiche/depot/", "Eigene Tarife als A/B-Modell rechnen", "fak-primary") + '</div></section>'
              '<section aria-labelledby="bestandteile"><h2 id="bestandteile">Was kostet neben dem Orderentgelt?</h2>'
              '<ol class="fak-steps"><li><strong>Depotgebühr.</strong> Ein Fixbetrag pro Monat oder Jahr, auch wenn du wenig handelst.</li>'
              '<li><strong>Order und Handelsplatz.</strong> Fixbetrag, Preis in Prozent vom Orderwert, Mindest- oder Höchstgebühr und mögliche Fremdkosten unterscheiden.</li>'
              '<li><strong>Geld-Brief-Spanne (Spread).</strong> Bei 99,90 € Geldkurs und 100,10 € Briefkurs beträgt die Spanne 0,20 € je Anteil. '
              'Ein angenommener sofortiger Kauf und Verkauf zu genau diesen Preisen kostet den Unterschied, noch vor Gebühren; reale Preise und Ausführungen können sich ändern.</li>'
              '<li><strong>Währung und Fonds.</strong> Prüfe den Preis einer Währungsumrechnung und die laufenden Fondskosten getrennt von den Brokergebühren.</li></ol>'
              '<p>Siehe auch <a href="/glossar/spread/">Spread im Glossar</a> und '
              '<a href="/lernpfade/lp-fa-06-depot-und-broker-verstehen/">Depot &amp; Broker im Lernpfad</a>.</p></section>'
              '<section aria-labelledby="preisblatt"><h2 id="preisblatt">Was sollte ins Vergleichsblatt?</h2>'
              '<p>Notiere für jeden Anbieter das Datum und die Quelle: aktuelle Depotgebühr, typische Ordergröße, Orderentgelt, '
              'Mindestgebühr, Handelsplatz, Währung und ggf. Sparplan-Ausführung separat. Vergleiche dieselbe Ausführung unter denselben Annahmen. '
              'Aktionskonditionen, Staffelpreise und Fremdkosten manuell prüfen, wenn das gewählte Rechenmodell sie nicht abbildet.</p>'
              '<p>Die <a href="/broker/">FA Broker-Übersicht</a> führt zu Anbieterprofilen. Der <a href="/vergleiche/depot/">Depotvergleich</a> '
              'stellt Modellkosten nebeneinander, ohne einen Broker zu empfehlen.</p></section>'
            + faq((
                ("Sind 0 € Ordergebühr gleich 0 € Kosten?", "Nein. Kurs-Spanne, Fremdspesen, Währungsumrechnung oder Fondsgebühren können trotzdem relevant sein."),
                ("Vergleiche ich Sparpläne wie Einzelorders?", "Nicht ohne Blick in das Preisverzeichnis. Für Sparplanausführungen und Einzelorders können unterschiedliche Preise und Regeln gelten."),
                ("Was ist ein guter Vergleichsmaßstab?", "Das eigene Nutzungsprofil. Vergleiche zum Beispiel dieselbe Orderzahl, Ordergröße, Produktart und Ausführung am selben Handelsplatz."),
            )) + sources((BAFIN, SPREAD)) + '</div><section aria-labelledby="fak-naechstes"><h2 id="fak-naechstes">Passend dazu</h2>'
            + cards((ETF, MARKETS)) + '</section></main>')

def markets():
    topics = (("indizes", "DAX, S&P 500 und Nasdaq"), ("vergleich", "Zeitraum, Variante und Währung"),
              ("lesen", "Meldungen lesen"), ("fragen", "Häufige Fragen"))
    return ('<main class="fak" id="fa-wissen">'
            + hero("FA Wissen / Börse einordnen", "Märkte verstehen",
                   "Ein Index fasst die Kursentwicklung ausgewählter Wertpapiere nach festen Regeln zusammen. "
                   "Damit zwei Prozentwerte vergleichbar sind, brauchst du dieselbe Zeitspanne, die Indexvariante und den Währungsbezug.",
                   a("/maerkte/", "Marktübersicht öffnen", "fak-primary") +
                   a("#lesen", "Drei Fragen für jede Schlagzeile", "fak-secondary"),
                   illustration("Einfacher Marktcheck", "% ist nicht gleich %",
                                "Erst prüfen, was gemessen wurde. Dann überlegen, was eine Bewegung erklären könnte."),
                   BASIS)
            + toc(topics)
            + '<div class="fak-flow"><section aria-labelledby="indizes"><h2 id="indizes">Was zeigen DAX, S&amp;P 500 und Nasdaq?</h2>'
              '<p><b>DAX:</b> deutscher Leitindex einer Auswahl großer, liquider Unternehmen nach dem Regelwerk der Deutschen Börse bzw. STOXX. '
              'In deutschen Medien ist mit DAX meist die Performancevariante gemeint.</p>'
              '<p><b>S&amp;P 500:</b> misst laut Indexanbieter die Entwicklung großer US-Unternehmen aus verschiedenen Branchen. '
              'Er ist kein Maß für alle US-Aktien oder die gesamte US-Wirtschaft.</p>'
              '<p><b>Nasdaq:</b> kann die Börse oder im Kurskontext einen Index meinen. Der Nasdaq Composite erfasst breit die in Frage kommenden '
              'an der Nasdaq gelisteten Aktien; der Nasdaq-100 beschränkt sich auf große Nicht-Finanzunternehmen an diesem Markt. Prüfe den Namen oder das Kürzel.</p>'
              '<p>Mehr zu <a href="/glossar/boersenindex/">Börsenindizes</a>, <a href="/glossar/was-ist-der-dax/">DAX</a> und '
              '<a href="/glossar/performanceindex/">Performanceindex</a> im Glossar.</p></section>'
              '<section aria-labelledby="vergleich"><h2 id="vergleich">Zeit, Indexvariante und Währung prüfen</h2>'
              '<ol class="fak-steps"><li><strong>Zeit:</strong> Vergleiche Schluss mit Schluss oder dieselben Zeitfenster. '
              'Ein US-Intraday-Wert hat nicht denselben Stand wie ein bereits abgeschlossener europäischer Handelstag.</li>'
              '<li><strong>Indexvariante:</strong> Kursindizes erfassen die Kursbewegung, Performance- oder Total-Return-Versionen berücksichtigen '
              'Ausschüttungen nach ihrer Methodik. Ein Vergleich zeigt sonst verschiedene Dinge.</li>'
              '<li><strong>Währung:</strong> Ein US-Kursplus ist für Euro-Anleger ohne Währungssicherung nicht exakt derselbe Prozentwert. '
              'Fiktives Beispiel: Ein Wert steigt von 100 auf 105 USD. Gleichzeitig steigt der Euro von 1,10 auf 1,15 USD. '
              'Umgerechnet steigt der Wert von etwa 90,91 € auf 91,30 €, also nur rund 0,43 % vor Kosten.</li></ol>'
              '<p>Kurszeit, Datenabruf und die Uhrzeit des Website-Builds sind nicht dasselbe. '
              'Auf FA zum Wert gehen und dort den zuletzt verfügbaren Kursstand prüfen.</p></section>'
              '<section aria-labelledby="lesen"><h2 id="lesen">Drei Fragen an eine Börsenschlagzeile</h2>'
              '<ol class="fak-steps"><li><strong>Was genau ist gestiegen oder gefallen?</strong> Aktie, Index, Branche oder eine andere Vergleichsgröße?</li>'
              '<li><strong>Wie breit ist die Bewegung?</strong> Ein gewichteter Index kann steigen, obwohl die Mehrzahl der Mitglieder fällt. '
              'Wenn wenige Schwergewichte stark steigen, kann ihr Einfluss größer sein als viele kleine Rückgänge. '
              'Marktbreite ergänzt den Indexwert, ersetzt ihn nicht.</li>'
              '<li><strong>Was ist belegt, was nur eine Erklärung?</strong> Eine Veröffentlichung und ein Kursausschlag können zeitlich zusammenfallen. '
              'Bestätige Veröffentlichung, Uhrzeit und Kontext; markiere mögliche Erklärungen als solche.</li></ol>'
              '<div class="fak-actions">' + a("/heatmap/", "Marktbreite in der Heatmap ansehen", "fak-secondary") +
              a("/berichte/", "Bericht mit festem Stand", "fak-secondary") +
              a("/lernpfade/lp-fa-07-boersenmeldungen-und-kurstabellen-lesen/", "Mit Beispiel im Lernpfad üben", "fak-secondary") + '</div></section>'
            + faq((
                ("Heißt DAX im Plus, dass die meisten Aktien steigen?", "Nein. Der Index gewichtet nicht jedes Unternehmen gleich. Um zu sehen, wie viele Titel steigen oder fallen, schau zusätzlich auf die Marktbreite und das betrachtete Aktienuniversum."),
                ("Warum zeigen zwei Portale verschiedene Zahlen?", "Sie können unterschiedliche Quellen, Handelsplätze, Währungen und Zeitpunkte nutzen. Prüfe zuerst Instrument, Variante, Bezugsperiode und Kurszeit."),
                ("Ist der Nasdaq-100 dasselbe wie der Nasdaq Composite?", "Nein. Der Nasdaq-100 besteht aus einer Auswahl großer Nicht-Finanzunternehmen; der Composite bildet das Nasdaq-Universum breiter ab."),
            )) + sources((DAX, SPX, NDX, IXIC, ECB)) + '</div>'
              '<section aria-labelledby="fak-naechstes"><h2 id="fak-naechstes">Passend dazu</h2>' + cards((ETF, DEPOT)) + '</section></main>')

PAGES = {
    HUB: ("Finanzwissen: ETF-Sparplan, Depotkosten und Märkte | finanz adjust", "Finanzwissen für deine nächste Frage.",
          "Drei FA-Ratgeber mit Quellen, nachvollziehbaren Beispielen und passenden Finanzrechnern: ETF-Sparplan, Brokergebühren und Börsenindizes.", intro_hub),
    ETF: ("ETF-Sparplan verstehen: Beispiel, Kosten und Kaufkraft | finanz adjust", "ETF-Sparplan verstehen",
          "Was können 100 Euro pro Monat über 20 Jahre ergeben? ETF-Sparplan mit vier Rechenbeispielen, Kosten-Check und Kaufkraft erklärt. Ohne Anlageempfehlung.", etf),
    DEPOT: ("Depotkosten verstehen: Ordergebühren und Spread | finanz adjust", "Depotkosten verstehen",
            "Depotgebühren, Orderentgelt, Spread und Fremdwährung erklärt. Mit fiktiven Jahreskosten für 1, 12 und 48 Orders und Link zum Depotvergleich.", depot),
    MARKETS: ("Märkte verstehen: DAX, S&P 500 und Nasdaq richtig lesen | finanz adjust", "Märkte verstehen",
              "Börsenindizes vergleichen: DAX, S&P 500 und Nasdaq, Kurs- und Performanceindex, Währung, Kurszeit und Marktbreite verständlich erklärt.", markets),
}

def build_fa_pillars(page, urls, out, base):
    """Use FA's normal page writer so canonicals, crumbs and sitemap match the rest."""
    base = base.rstrip("/")
    shutil.copyfile(Path(__file__).with_name("fa-pillars.css"), Path(out) / "fa-pillars.css")
    for route, (title, heading, desc, render) in PAGES.items():
        crumbs = [(HUB, "Wissen")] + ([(route, heading)] if route != HUB else [])
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": heading,
               "url": base + route, "description": desc, "inLanguage": "de-DE",
               "hasPart": [{"@type": "WebPage", "url": base + p, "name": card[2]} for p, card in CARDS.items()]}] if route == HUB else [{
                   "@context": "https://schema.org", "@type": "Article", "mainEntityOfPage": base + route,
                   "headline": heading, "description": desc, "inLanguage": "de-DE", "datePublished": PUBLISHED,
                   "author": {"@type": "Organization", "name": "FA Redaktion", "url": base + "/redaktion/"},
                   "publisher": {"@type": "NewsMediaOrganization", "name": "finanz adjust", "url": base + "/"},
               }]
        urls.append(page(route, title, desc, render(), ld=ld, act=HUB, crumbs=crumbs))
        _attach_css(Path(out) / route.strip("/") / "index.html")

RELATED = {
    "/etf-kostencheck/": (ETF, DEPOT),
    "/lernpfade/": (HUB,),
    "/lernpfade/lp-fa-04-etf-einstieg/": (ETF,),
    "/lernpfade/lp-fa-05-sparplan/": (ETF,),
    "/lernpfade/lp-fa-06-depot-und-broker-verstehen/": (DEPOT,),
    "/lernpfade/lp-fa-07-boersenmeldungen-und-kurstabellen-lesen/": (MARKETS,),
    "/glossar/was-ist-ein-etf/": (ETF,),
    "/glossar/gesamtkostenquote/": (ETF,),
    "/glossar/spread/": (DEPOT,),
    "/glossar/was-ist-der-dax/": (MARKETS,),
    "/rechner/": (ETF, DEPOT),
    "/rechner/sparplan/": (ETF,),
    "/rechner/etf-kosten/": (ETF,),
    "/rechner/inflation/": (ETF,),
    "/vergleiche/depot/": (DEPOT,),
    "/broker/": (DEPOT,),
    "/maerkte/": (MARKETS,),
}

def _with_css(text):
    return text if CSS in text else text.replace("</head>", CSS + "</head>", 1)

def _attach_css(path):
    text = path.read_text(encoding="utf-8")
    path.write_text(_with_css(text), encoding="utf-8")

def attach_fa_pillar_links(out):
    """Add reciprocal links after core sections without rebuilding their templates."""
    for route, targets in RELATED.items():
        path = Path(out) / route.strip("/") / "index.html"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if "data-fa-pillar-related" in text:
            continue
        links = (a(HUB, "Zum FA-Wissensbereich") if p == HUB else a(p, CARDS[p][2]) for p in targets)
        block = ('<aside class="fak-related" data-fa-pillar-related aria-label="Passende FA-Ratgeber">'
                 '<p class="fak-kicker">FA Wissen</p><p><strong>Zum Weiterlesen:</strong> '
                 + " · ".join(links) + '</p></aside>')
        marker = "</main>" if "</main>" in text else "<footer"
        if marker in text:
            path.write_text(_with_css(text.replace(marker, block + marker, 1)), encoding="utf-8")

    # Offer the worksheet only after readers can see the explanation or run their calculation.
    for route in (ETF, "/rechner/etf-kosten/", "/rechner/sparplan/"):
        path = Path(out) / route.strip("/") / "index.html"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if "data-fa-costcheck-related" in text:
            continue
        marker = "</main>" if "</main>" in text else "<footer"
        if marker in text:
            block = ('<aside class="fak-related" data-fa-costcheck-related aria-label="Kostencheck Arbeitsblatt">'
                     '<p class="fak-kicker">Kostenloses Arbeitsblatt</p><p><strong>Zwei ETF-Angebote zur Hand?</strong> '
                     'Fonds-, Broker- und Ausführungskosten auf einem Blatt erfassen. '
                     '<a href="/etf-kostencheck/">ETF-Kostencheck öffnen</a> · Kein Konto, keine E-Mail.</p></aside>')
            path.write_text(_with_css(text.replace(marker, block + marker, 1)), encoding="utf-8")
