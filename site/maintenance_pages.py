# Maintenance-Modus (Compliance, 07.12.2026): die Signup-Seite des Wochenbriefings
# bleibt auf ausdruecklichen Wunsch des Owners (10.12.2026) erreichbar, inklusive
# Bestaetigungs- und Abmeldeseite. Alles andere der Site bleibt abgeschaltet.
# Wird NUR aus dem Maintenance-Zweig von build.py aufgerufen.
import os
import newsletter_fa
import legal_texts

SHELL = ('<!doctype html><html lang="de"><head><meta charset="utf-8">'
 '<meta name="viewport" content="width=device-width,initial-scale=1">'
 '<title>%s</title><meta name="robots" content="noindex,nofollow,noarchive">'
 '<link rel="icon" href="/logo.svg" type="image/svg+xml">'
 '</head><body style="margin:0;font-family:system-ui,sans-serif;background:#f6f6f6;color:#1c1917">'
 '%s</body></html>')

PAUSE_NOTE = ('<p class="fanl-help"><strong>Hinweis:</strong> Der Versand des Wochenrückblicks ist '
 'derzeit pausiert. Anmeldungen bleiben gespeichert (Double-Opt-In) und erhalten den '
 'Wochenrückblick, sobald er wieder erscheint.</p>')

def _write(out_dir, slug, title, body):
    d = os.path.join(out_dir, slug)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(SHELL % (title, body))

def _weekly(text):
    # Owner-Entscheid (10.12.2026): neue Seiten nennen keinen Wochentag mehr.
    return (text.replace('Sonntags per E-Mail', 'Wöchentlich per E-Mail')
                .replace('sonntags per E-Mail', 'wöchentlich per E-Mail'))

def write_nl_pages(out_dir):
    # Signup-Formular mit Pausen-Hinweis direkt über dem Formular.
    form = newsletter_fa.FORM.replace(
        '<p class="fanl-help">Kein Konto nötig.',
        PAUSE_NOTE + '<p class="fanl-help">Kein Konto nötig.')
    _write(out_dir, 'newsletter', 'Wochenbriefing anmelden | finanz adjust',
           newsletter_fa.CSS + _weekly(form))
    _write(out_dir, 'newsletter-bestaetigt', 'Anmeldung bestätigen | finanz adjust',
           newsletter_fa.CSS + _weekly(newsletter_fa.CONFIRMED))
    _write(out_dir, 'abmelden', 'Wochenbriefing abmelden | finanz adjust',
           newsletter_fa.CSS + newsletter_fa.ABMELDEN)
    # Rechtsseiten mit ausliefern: der Einwilligungstext verlinkt die
    # Datenschutzerklaerung (Anker #wochenbriefing), Impressum gehoert dazu.
    dsg = legal_texts.DSG.replace(
        '<h2>Ihre Rechte</h2>', newsletter_fa.DSG_SECTION + '<h2>Ihre Rechte</h2>')
    _write(out_dir, 'datenschutz', 'Datenschutz | finanz adjust',
           _weekly(dsg))
    _write(out_dir, 'impressum', 'Impressum | finanz adjust', legal_texts.IMP)
    print('maintenance: newsletter signup pages written')
