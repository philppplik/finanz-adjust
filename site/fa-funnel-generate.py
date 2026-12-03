"""Generate the printable/fillable FA workbook; only this authoring step needs ReportLab."""
import base64
from decimal import Decimal
from fa_funnel import SCENARIO
from io import BytesIO
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

font_dir = Path(os.environ.get('FA_WORKBOOK_FONT_DIR', '/usr/share/fonts/truetype/liberation'))
for label, filename in (('FASans', 'LiberationSans-Regular.ttf'), ('FASans-Bold', 'LiberationSans-Bold.ttf')):
    pdfmetrics.registerFont(TTFont(label, str(font_dir / filename)))

C = colors.HexColor
INK=C('#141F35'); SUB=C('#4B5B73'); BLUE=C('#164FAE'); NAVY=C('#13264A')
PALE=C('#ECF3FF'); EDGE=C('#C9D8F0'); WHITE=C('#FFFFFF')
W,H=A4; M=45; BW=W-2*M
stream=BytesIO()
can=canvas.Canvas(stream,pagesize=A4,invariant=1,pageCompression=1)
can.setTitle('FA ETF-Kostencheck: Arbeitsblatt')
can.setAuthor('finanz adjust')
can.setSubject('Kosten zweier Angebote einordnen; Rechenbeispiel und ausfüllbarer Vergleich')


def euro(amount):
    return f'{amount:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.') + ' €'


def example_end(fee):
    return Decimal(10000) * (Decimal('1.05') * (1 - fee)) ** 10


value_a, value_b = [example_end(Decimal(rate)) for rate in ('0.002', '0.006')]


def write(text,x,y,size=11,weight='FASans',color=INK):
    can.setFont(weight,size); can.setFillColor(color); can.drawString(x,y,text)


def paragraph(text,x,y,width=BW,size=11,leading=16,color=SUB):
    for line in simpleSplit(text,'FASans',size,width):
        write(line,x,y,size,color=color)
        y-=leading
    return y


def block(x,y,w,h,fill=PALE,stroke=None,r=12):
    can.setFillColor(fill)
    if stroke: can.setStrokeColor(stroke)
    can.roundRect(x,y,w,h,r,fill=1,stroke=int(bool(stroke)))


def header(step,title,kicker):
    block(37,678,W-74,127,NAVY,r=14)
    write(f'FINANZ ADJUST   /   ARBEITSBLATT 01   /   {step}',53,782,9,'FASans-Bold',C('#B9D2FF'))
    write(title,53,737,30,'FASans-Bold',WHITE)
    write(kicker,53,705,11,color=C('#D2E4FF'))


def footer(page):
    can.setStrokeColor(EDGE); can.line(M,49,W-M,49)
    write('FINANZ ADJUST   /   ETF-KOSTENCHECK   /   VERSION 1.0',M,31,8,'FASans-Bold',SUB)
    can.setFont('FASans-Bold',8); can.setFillColor(BLUE); can.drawRightString(W-M,31,f'{page} / 3')


def source(label,url,x,y):
    write(label,x,y,10,'FASans-Bold',BLUE)
    wid=can.stringWidth(label,'FASans-Bold',10)
    can.linkURL(url,(x,y-3,x+wid,y+11),relative=0,thickness=0)


header('01','Wo stehen die Kosten?','Drei Kostenspuren, drei verschiedene Dokumente.')
paragraph('Erst gleiche Voraussetzungen festlegen: gleicher Index oder dieselbe Anlagestrategie, gleicher Kaufbetrag, gleicher Rhythmus. Kosten allein sagen nicht, ob zwei ETFs das Gleiche abbilden.',M,650)
for n,y,title,label,body in [
    ('01',501,'Laufende Kosten des Fonds','Lesen: aktuelles Basisinformationsblatt',
     'Achte auf laufende Kosten und ausgewiesene Transaktionskosten. Die oft gezeigte TER ist nicht automatisch mit den gesamten Kosten gleichzusetzen. Prüfe, welche Posten in der jeweiligen Zahl enthalten sind.'),
    ('02',374,'Kosten deines Brokers','Lesen: Preisverzeichnis und Ex-ante-Kosteninformation',
     'Achte auf Gebühren pro Kauf oder Sparplanausführung, Mindestgebühren, Bedingungen und eventuelle Depotkosten. Befristete Aktionen getrennt von Standardpreisen notieren.'),
    ('03',247,'Kosten bei der Ausführung','Lesen: Ordervorschau und Kurs-/Handelsplatzangaben',
     'Der Spread ist der Abstand zwischen Kauf- und Verkaufskurs. Er schwankt und ist nicht dasselbe wie die Ordergebühr. Vergleiche nach Möglichkeit gleiche Zeitpunkte und Handelsbedingungen; Währungsumrechnung separat prüfen.'),
]:
    block(M,y,BW,111,PALE)
    write(n,M+15,y+82,15,'FASans-Bold',BLUE)
    write(title,M+60,y+83,17,'FASans-Bold')
    write(label,M+60,y+63,10,'FASans-Bold',BLUE)
    paragraph(body,M+60,y+44,BW-75,10,13)
write('Nicht doppelt zählen.',M,213,15,'FASans-Bold')
paragraph('Ein Gesamtwert aus der Kosteninformation kann bereits Einzelposten enthalten. Vergleiche die Posten zunächst getrennt und übernimm dieselbe Gebühr nur einmal ins Modell. Wenn dir eine Zahl fehlt, notiere „offen“ statt 0.',M,192)
write('Unterlagen und Quellen',M,126,11,'FASans-Bold')
source('BaFin: Einmaleins der Geldanlage','https://www.bafin.de/DE/Verbraucher/GeldanlageWertpapiere/Grundregeln_der_Geldanlage/Grundregeln_der_Geldanlage_node.html',M,105)
source('EU-PRIIPs: Basisinformationsblatt, Art. 8','https://eur-lex.europa.eu/eli/reg/2014/1286/oj/deu',M,86)
footer(1);can.showPage()

header('02','Was macht der Unterschied?','Ein vereinfachtes Rechenbeispiel, keine Prognose.')
paragraph('Zwei fiktive Varianten starten mit je 10.000 €. Beide haben im Modell 5 % jährliche Bruttorendite, zehn Jahre Laufzeit und keine weiteren Einzahlungen. Nur die laufenden jährlichen Kosten unterscheiden sich.',M,646)
vals=[('VARIANTE A','0,20 %',euro(value_a),M),('VARIANTE B','0,60 %',euro(value_b),M+BW/2+7)]
for name,fee,result,x in vals:
    block(x,467,BW/2-7,112,PALE)
    write(name,x+15,555,10,'FASans-Bold',BLUE)
    write(fee+' laufende Kosten p. a.',x+15,531,11,'FASans-Bold')
    write(result,x+15,493,29,'FASans-Bold')
block(M,368,BW,80,NAVY)
write('RUND 630 € MODELLUNTERSCHIED',M+15,418,16,'FASans-Bold',WHITE)
paragraph('Die Differenz von 628,50 € enthält auch entgangenen Zinseszinseffekt im Modell. Sie ist weder eine ausgewiesene Gebühr noch ein versprochener Sparbetrag.',M+15,397,BW-30,10,14,C('#DBE9FF'))
write('So kommt die Zahl zustande',M,340,15,'FASans-Bold')
write('Endwert = 10.000 € × [(1 + 0,05) × (1 − Kostensatz)]^10',M,315,14,'FASans-Bold',BLUE)
paragraph('Der Kostensatz ist 0,002 bei Variante A und 0,006 bei B. Wie im FA-ETF-Kostenrechner werden Rendite- und Kostenfaktor multipliziert; ohne Sparrate gilt dieselbe Formel auch bei monatlicher Rechnung. Steuern, Inflation, Kursschwankungen, Spreads und Brokerkosten bleiben außen vor.',M,289)
write('Mini-Check: Eine feste Gebühr relativ zur Sparrate',M,222,15,'FASans-Bold')
paragraph('1 € pro Ausführung entspricht bei einer Sparrate von 25 € rechnerisch 4 % dieser Zahlung, bei 100 € nur 1 %. Das ist keine jährliche Fondsgebühr und gehört nicht ungeprüft zur TER addiert.',M,200)
source('Dieses Beispiel im FA-ETF-Kostenrechner öffnen','https://finanz-adjust.de'+SCENARIO,M,128)
footer(2);can.showPage()

header('03','Dein Vergleich A/B','Digital ausfüllen oder ausdrucken. Keine Anmeldung nötig.')
paragraph('Nutze Quellen mit Datum. Unklare Kosten bleiben „offen“. Digitale Eingaben bleiben in deiner gespeicherten PDF-Kopie und werden von diesem Dokument nicht übertragen.',M,650)
lf=158; gap=9; fw=(BW-lf-gap)/2; xa=M+lf; xb=xa+fw+gap
write('ANGEBOT A',xa,592,11,'FASans-Bold',BLUE)
write('ANGEBOT B',xb,592,11,'FASans-Bold',BLUE)
rows=[
    ('Produkt / ISIN','Produkt oder ISIN'),
    ('Index / Vergleichsbasis','Index oder Vergleichsbasis'),
    ('Betrag / Kaufhäufigkeit','Betrag und Kaufhäufigkeit'),
    ('Laufende Kosten p. a.','Laufende Kosten pro Jahr'),
    ('Einmalig / je Ausführung','Einmalige Gebühr oder je Ausführung'),
    ('Spread / Umrechnung','Spread oder Währungsumrechnung'),
    ('Quelle / Stand','Quellenangabe und Stand'),
    ('Noch offen','Offene Fragen'),
]
for i,(label,tip) in enumerate(rows):
    y=551-i*43
    write(label,M,y+10,10,'FASans-Bold')
    for key,x in [('A',xa),('B',xb)]:
        can.acroForm.textfield(name=f'field_{key}_{i+1}',tooltip=f'{key}: {tip}',
            x=x,y=y,width=fw,height=30,maxlen=80,
            fontName='Helvetica',fontSize=9,textColor=INK,fillColor=PALE,
            borderColor=EDGE,borderWidth=.8,forceBorder=True,annotationFlags='print')
write('Letzter Blick vor dem Vergleich',M,208,15,'FASans-Bold')
paragraph('Vergleiche gleichartige Produkte und dieselbe Handelsweise? Sind einmalige und laufende Kosten getrennt? Hast du unklare Beträge offengelassen? Speichere nach dem Ausfüllen eine Kopie.',M,186)
source('FA: Depotkosten und Handelsstil einordnen','https://finanz-adjust.de/vergleiche/depot/',M,130)
paragraph('Nur zur Information; keine Anlageberatung, Empfehlung oder Renditeprognose.',M,102,size=9)
footer(3);can.showPage();can.save()
out=Path(__file__).with_name('fa-funnel-etf-kostencheck.b64')
out.write_bytes(base64.b64encode(stream.getvalue())+b'\n')
