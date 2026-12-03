# Wochenbriefing-Seiten (Newsletter) fuer finanz adjust.
# Anmeldung laeuft ueber das Backend daily-hob-newsletter.vercel.app (Double-Opt-In, Resend).
from pathlib import Path

API = 'https://daily-hob-newsletter.vercel.app/lw/api/fasub'

CONSENT = ('Ja, ich m\u00f6chte den kostenlosen Wochenr\u00fcckblick von finanz adjust erhalten '
 '(sonntags per E-Mail, jederzeit abbestellbar). Ich kann meine Einwilligung jederzeit mit Wirkung '
 'f\u00fcr die Zukunft widerrufen, z. B. \u00fcber den Abmeldelink in jeder E-Mail oder per E-Mail an '
 '<a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a>. '
 'Der Versand erfolgt \u00fcber den Dienstleister Resend (PLUS FIVE FIVE, Inc., USA); eine \u00dcbermittlung '
 'in die USA kann dabei stattfinden; Details in der <a href="/datenschutz/#wochenbriefing">Datenschutzerkl\u00e4rung</a>.')

CSS = """<style>
.fanl {box-sizing:border-box;max-width:1180px;padding:clamp(24px,5vw,68px) clamp(16px,4vw,36px)}
.fanl * {box-sizing:border-box}
.fanl .fanl-hero {display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);grid-template-areas:"intro form" "detail form";gap:16px clamp(24px,5vw,76px);align-items:start}
.fanl .fanl-intro {grid-area:intro}
.fanl .fanl-extras {grid-area:detail}
.fanl #fanl-signup {grid-area:form;scroll-margin-top:84px}
.fanl .fanl-kicker {margin:0 0 12px;color:var(--ac,#1552a1);font-size:.77rem;letter-spacing:.1em;font-weight:750;text-transform:uppercase}
.fanl h1 {margin:0 0 14px;font-size:clamp(34px,5.3vw,64px);line-height:1.04;letter-spacing:-.04em;text-wrap:balance}
.fanl h2 {margin:0 0 10px;font-size:clamp(20px,3vw,26px);line-height:1.15}
.fanl p {max-width:65ch}
.fanl .fanl-lead {font-size:clamp(16px,2.4vw,19px);line-height:1.55}
.fanl .fanl-benefits {padding:0;list-style:none;margin:23px 0}
.fanl .fanl-benefits li {margin:14px 0;padding-inline-start:15px;border-inline-start:2px solid var(--b,#b9c2d0)}
.fanl .fanl-detail {display:block;color:var(--mut,#526070);font-size:14px;margin-top:3px}
.fanl .fanl-card {background:var(--p,#fff);border:1px solid var(--b,#b9c2d0);border-radius:18px;padding:clamp(18px,3.8vw,32px)}
.fanl .fanl-card h2 {margin-bottom:6px}
.fanl .fanl-card>p {margin:0}
.fanl label.el {display:block;font-weight:650;margin:17px 0 6px}
.fanl input[type=email] {width:100%;min-height:48px;padding:10px 12px;border:1px solid var(--mut,#526070);border-radius:9px;font:inherit;background:var(--bg,#fff);color:inherit}
.fanl .cons {display:flex;align-items:flex-start;gap:12px;margin:12px 0;font-size:14px;line-height:1.5;padding:6px 0;cursor:pointer}
.fanl .cons input {width:20px;height:20px;margin:1px 0 0;flex:none;accent-color:var(--ac,#1552a1)}
.fanl .hp {position:absolute;inset:auto auto auto -10000px;width:1px;height:1px;overflow:hidden}
.fanl .msg {margin:10px 0 0;font-size:15px;line-height:1.45;overflow-wrap:anywhere}
.fanl .msg:empty {margin:0}
.fanl .msg.ok {color:#116632}
.fanl .msg.err {color:#9e2119}
.fanl .fanl-help {font-size:14px;line-height:1.5;color:var(--mut,#526070);margin:10px 0}
.fanl .fanl-card .fanl-help {margin:10px 0}
html[data-theme=dark] .fanl .msg.ok {color:var(--up,#2fbb92)}
html[data-theme=dark] .fanl .msg.err {color:var(--dn,#f27070)}
html[data-theme=dark] .fanl .fanl-help {color:var(--mut,#a2a2a2)}
.fanl .fanl-start {display:inline-flex;align-items:center;min-height:44px;font-weight:650;color:var(--ac,#1552a1);text-decoration:underline;text-underline-offset:.2em}
.fanl .fanl-submit {width:100%;min-height:48px;cursor:pointer;border:0;border-radius:10px;padding:10px 14px;font:inherit;font-weight:700;color:#fff;background:#154c99}
.fanl .fanl-submit:hover {background:#123872}
.fanl .fanl-submit:disabled {opacity:.65;cursor:progress}
.fanl :is(input,button,a):focus-visible {outline:3px solid var(--ac,#1552a1);outline-offset:3px}
.fanl .fanl-example {border-top:1px solid var(--b,#b9c2d0);padding-top:18px;margin-top:24px}
.fanl .fanl-example h2 {font-size:20px}
.fanl .fanl-example-links {display:flex;flex-wrap:wrap;gap:2px 18px}
.fanl .fanl-example-links a {display:inline-flex;align-items:center;min-height:44px}
.fanl .fanl-steps {padding-inline-start:22px;margin:13px 0 0;color:var(--mut,#526070);font-size:14px;line-height:1.55}
.fanl [hidden] {display:none!important}
@media (max-width:800px) {
  .fanl .fanl-hero {grid-template-columns:minmax(0,1fr);grid-template-areas:"intro" "form" "detail";gap:24px}
}
</style>"""

FORM = """<div class="pg fanl"><div class="fanl-hero">
<section class="fanl-intro" aria-labelledby="fanl-title">
<p class="fanl-kicker">finanz adjust / Wochenbriefing</p>
<h1 id="fanl-title">Was die Märkte diese Woche bewegt hat.</h1>
<p class="fanl-lead">Ein Wochenrückblick zum Einordnen statt hundert offene Tabs. Sonntags per E-Mail, kostenlos und jederzeit abbestellbar.</p>
<a class="fanl-start" href="#fanl-signup">Wochenbriefing abonnieren ↓</a>
</section>
<section class="fanl-card" id="fanl-signup" tabindex="-1" aria-labelledby="fanl-signup-title">
<h2 id="fanl-signup-title">Hol dir den Wochenrückblick</h2>
<p class="fanl-help">Kein Konto nötig. Bestätige deine Anmeldung über den Link in der ersten E-Mail.</p>
<noscript><p class="fanl-help">Zum Anmelden muss JavaScript aktiv sein. Die <a href="/berichte/">Tagesberichte</a> sind auch ohne Anmeldung verfügbar.</p></noscript>
<form id="fanl-f" method="post" novalidate hidden>
<label class="el" for="fanl-e">E-Mail-Adresse</label>
<input type="email" id="fanl-e" name="email" autocomplete="email" required aria-describedby="fanl-doi">
<label class="cons"><input type="checkbox" id="fanl-c" required><span>""" + CONSENT + """</span></label>
<div class="hp" aria-hidden="true" inert><label>Website <input type="text" id="fanl-website" name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="fanl-submit" id="fanl-submit" type="submit">Kostenlos anmelden</button>
<p class="msg" id="fanl-m" role="status" aria-atomic="true"></p>
<ol class="fanl-steps" id="fanl-doi"><li>E-Mail-Adresse eingeben und einwilligen.</li><li>Postfach prüfen und den Bestätigungslink anklicken.</li><li>Erst danach ist dein Abo aktiv.</li></ol>
</form>
</section>
<div class="fanl-extras">
<ul class="fanl-benefits">
  <li><strong>Marktbewegungen</strong><span class="fanl-detail">Welche Indizes und Themen die Woche geprägt haben.</span></li>
  <li><strong>Nachrichten mit Kontext</strong><span class="fanl-detail">Schlagzeilen und Einordnungen aus der FA-Redaktion.</span></li>
  <li><strong>Weiterlesen, wenn du mehr wissen willst</strong><span class="fanl-detail">Ausgewählte FA-Artikel und Quellen für den nächsten Klick.</span></li>
</ul>
<section class="fanl-example" aria-labelledby="fanl-example-title">
<h2 id="fanl-example-title">Erst mal reinlesen?</h2>
<p class="fanl-help">So arbeitet die Redaktion: Schau dir den frei zugänglichen Tagesbericht oder die neuesten FA-Artikel an. Das ist keine verschickte Newsletter-Ausgabe.</p>
<div class="fanl-example-links"><a href="/berichte/">Gratis-Tagesbericht ansehen</a><a href="/artikel/">FA-Artikel lesen</a></div>
</section>
</div>
</div></div>
<script>(function(){
  "use strict";
  var form=document.getElementById("fanl-f");
  var status=document.getElementById("fanl-m");
  var email=document.getElementById("fanl-e");
  var consent=document.getElementById("fanl-c");
  var button=document.getElementById("fanl-submit");
  var trap=document.getElementById("fanl-website");
  var pending=false;
  function message(kind,text){
    status.className="msg"+(kind?" "+kind:"");
    status.textContent=text;
  }
  function markInvalid(field,text) {
    field.setAttribute("aria-invalid","true");
    field.setAttribute("aria-errormessage","fanl-m");
    message("err",text);
    field.focus();
  }
  function clearInvalid(field) {
    field.removeAttribute("aria-invalid");
    field.removeAttribute("aria-errormessage");
  }
  email.addEventListener("input",function(){clearInvalid(email)});
  consent.addEventListener("change",function(){clearInvalid(consent)});
  form.addEventListener("submit",async function(ev){
    ev.preventDefault();
    if(pending)return;
    clearInvalid(email);
    clearInvalid(consent);
    email.value=email.value.trim();
    if(!email.validity.valid){
      markInvalid(email,"Bitte gib eine gültige E-Mail-Adresse ein.");
      return;
    }
    if(!consent.checked){
      markInvalid(consent,"Bitte bestätige die Einwilligung, um dich anzumelden.");
      return;
    }
    pending=true;
    button.disabled=true;
    message("","Wird gesendet …");
    try {
      var response=await fetch("__FA_API__",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({email:email.value,consent:consent.checked,website:trap.value})
      });
      var result=await response.json().catch(function(){return null});
      if(!response.ok||!result||!result.ok){
        message("err","Die Anmeldung hat nicht geklappt. Prüfe deine Adresse oder versuche es später erneut.");
        return;
      }
      form.reset();
      message("ok","Fast geschafft: Schau in dein Postfach (auch im Spam-Ordner) und klicke auf den Bestätigungslink. Erst dann bist du angemeldet.");
    } catch (e) {
      message("err","Die Verbindung ist fehlgeschlagen. Bitte versuche es später erneut.");
    } finally {
      button.disabled=false;
      pending=false;
    }
  });
  form.hidden=false;
})()</script>"""

CONFIRMED = """<div class="pg fanl"><section class="fanl-card" aria-labelledby="fanl-result-title">
<p class="fanl-kicker">finanz adjust / Wochenbriefing</p>
<h1 id="fanl-result-title">Wochenbriefing</h1>
<p id="fanl-ok" hidden>Deine Anmeldung ist bestätigt. Den Wochenrückblick bekommst du sonntags per E-Mail.</p>
<p id="fanl-err" hidden>Der Bestätigungslink ist ungültig oder abgelaufen. Du kannst dich jederzeit erneut <a href="/newsletter/">anmelden</a>.</p>
<noscript><p>Der Status des Bestätigungslinks kann ohne JavaScript hier nicht angezeigt werden.</p></noscript>
<div class="fanl-example-links"><a href="/">Zum Marktüberblick</a><a href="/berichte/">Zum kostenlosen Tagesbericht</a></div>
</section></div>
<script>(function(){
  var isError=new URLSearchParams(location.search).get("e")==="1";
  document.getElementById("fanl-result-title").textContent=isError?"Bestätigung fehlgeschlagen":"Anmeldung bestätigt";
  document.getElementById(isError?"fanl-err":"fanl-ok").hidden=false;
})()</script>"""

FORM = FORM.replace("__FA_API__", API)

ABMELDEN = '''<div class="pg"><h1>Wochenbriefing abmelden</h1>
<p>Jede Ausgabe des Wochenbriefings enth\u00e4lt am Ende einen Abmeldelink. Ein Klick darauf beendet den Versand sofort und zuverl\u00e4ssig, ohne Anmeldung und ohne R\u00fcckfragen.</p>
<p>Alternativ kannst du deine Einwilligung jederzeit per E-Mail an <a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a> widerrufen.</p></div>'''

DSG_SECTION = ('<h2 id="wochenbriefing">Wochenbriefing (Newsletter)</h2><p>Auf der Seite '
 '<a href="/newsletter/">Wochenbriefing</a> k\u00f6nnen Sie sich freiwillig f\u00fcr unseren kostenlosen '
 'Wochenr\u00fcckblick (sonntags per E-Mail) anmelden. Wir verarbeiten dabei Ihre E-Mail-Adresse sowie '
 'Anmelde- und Best\u00e4tigungszeitpunkt, die Version des Einwilligungstextes und die IP-Adresse als '
 'Einwilligungsnachweis (Art. 6 Abs. 1 lit. a DSGVO, \u00a7 7 Abs. 2 UWG). Die Anmeldung erfolgt im '
 'Double-Opt-In: Wir senden Ihnen eine einmalige Best\u00e4tigungsmail; erst nach Ihrem Klick auf den Link '
 'darin ist die Anmeldung aktiv. Die E-Mails (Best\u00e4tigung und Wochenr\u00fcckblick) versenden wir \u00fcber '
 'den Dienstleister Resend (PLUS FIVE FIVE, Inc., USA). Resend ver\u00f6ffentlicht einen '
 'Auftragsverarbeitungsvertrag (Data Processing Addendum), der nach Angaben des Anbieters automatisch mit '
 'der Nutzung des Dienstes gilt und EU-Standardvertragsklauseln enth\u00e4lt; eine \u00dcbermittlung in die USA '
 'kann dabei stattfinden. In unseren E-Mails werden keine Tracking-Pixel und keine Cookies gesetzt. Sie '
 'k\u00f6nnen Ihre Einwilligung jederzeit mit Wirkung f\u00fcr die Zukunft widerrufen, z. B. \u00fcber den '
 'Abmeldelink in jeder E-Mail oder per E-Mail an philipp.l.paulik@gmail.com.</p>')

def _noindex(path):
    html = path.read_text(encoding="utf-8")
    html = html.replace('<meta name="robots" content="index,follow,max-image-preview:large">',
                        '<meta name="robots" content="noindex,follow">')
    path.write_text(html, encoding="utf-8")


def build(page, out_dir):
    signup = page("/newsletter/", "Kostenloses Wochenbriefing zu Börse und Märkten | finanz adjust",
        "Was hat die Märkte bewegt? Der kostenlose Wochenrückblick von finanz adjust: Marktbewegungen, Nachrichten und Artikel sonntags per E-Mail. Jederzeit abbestellbar.",
        CSS + FORM, crumbs=[("/newsletter/", "Wochenbriefing")])
    page("/newsletter-bestaetigt/", "Anmeldung bestätigen | finanz adjust",
        "Bestätigung der Anmeldung zum Wochenbriefing von finanz adjust.", CSS + CONFIRMED)
    page("/abmelden/", "Wochenbriefing abmelden | finanz adjust",
        "So melden Sie sich vom Wochenbriefing von finanz adjust ab.", ABMELDEN)
    for slug in ("newsletter-bestaetigt", "abmelden"):
        _noindex(Path(out_dir) / slug / "index.html")
    # Confirmation and unsubscribe utility routes should not be advertised to crawlers.
    return [signup]
