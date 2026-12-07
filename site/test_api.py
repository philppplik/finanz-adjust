#!/usr/bin/env python3
"""Tests fuer die FA Partner-API v1 (site/api.py). Laeuft lokal ohne Build: python3 site/test_api.py"""
import json, os, sys, tempfile, shutil, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import api

BASE = 'https://www.finanz-adjust.de'
NOW = datetime.datetime(2026, 12, 7, 12, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=1)))

ARTS = [
    {'slug': 'markt-heute', 'title': 'Markt heute', 'description': 'd1', 'section': 'markt',
     'date': '2026-12-07T10:00:00+01:00', 'image': '/images/markt-heute.jpg'},
    {'slug': 'news-ueberblick-mittag', 'title': 'Ueberblick gross', 'description': 'd2', 'section': 'Überblick',
     'date': '2026-12-07T09:00:00+01:00', 'image': '/images/news-ueberblick-mittag.jpg'},
    {'slug': 'news-ueberblick-morgen', 'title': 'Ueberblick klein', 'description': 'd3', 'section': 'ueberblick',
     'date': '2026-12-07T08:00:00+01:00', 'image': '/images/news-ueberblick-morgen.jpg'},
    {'slug': 'etf-sparplan', 'title': 'ETF Sparplan', 'description': 'd4', 'section': 'einordnung',
     'date': '2026-12-06T10:00:00+01:00'},
]

def pubdate(a):
    return a['date']

def mdate(a):
    return a.get('modified', a['date'])

PAGES = {}
def stub_page(path, title, desc, body, ld=None, **kw):
    PAGES[path] = body
    return path

def main():
    out = tempfile.mkdtemp()
    try:
        open(os.path.join(out, 'logo.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg"></svg>')
        api.build(ARTS, stub_page, out, BASE, pubdate, mdate)

        # Test 1: Endpunkte, Feldvertrag, Sortierung
        d = os.path.join(out, 'api', 'v1')
        arts = json.load(open(os.path.join(d, 'articles.json')))
        assert arts['version'] == '1' and arts['site'] == 'finanz adjust' and arts['base'] == BASE
        assert arts['count'] == 4 and len(arts['articles']) == 4
        e = arts['articles'][0]
        assert list(e.keys()) == api.FIELDS, list(e.keys())
        assert e['id'] == 'fa:markt-heute' and e['kind'] == 'artikel'
        assert e['url'] == BASE + '/artikel/markt-heute/' and e['source'] == 'finanz adjust'
        assert e['image'] == BASE + '/images/markt-heute.jpg'
        assert arts['articles'][3]['image'] == ''  # ohne Bild bleibt das Feld leer, aber vorhanden
        kinds = {a['id']: a['kind'] for a in arts['articles']}
        assert kinds['fa:news-ueberblick-mittag'] == 'ueberblick'  # 'Überblick' gross geschrieben
        assert kinds['fa:news-ueberblick-morgen'] == 'ueberblick'

        # Test 2: no-overview + latest schliessen Ueberblicke (beide Schreibweisen) aus
        noov = json.load(open(os.path.join(d, 'articles-no-overview.json')))
        assert noov['count'] == 2
        assert all(a['kind'] == 'artikel' for a in noov['articles'])
        latest = json.load(open(os.path.join(d, 'latest.json')))
        assert latest['count'] == 2 and latest['articles'][0]['id'] == 'fa:markt-heute'

        # Test 3: Doku + Widget geschrieben, Widget ohne Ueberblick, CSP/noindex
        assert '/api/' in PAGES and '/api/v1/articles.json' in PAGES['/api/']
        assert '/embed-rss-feed/' in PAGES and 'iframe' in PAGES['/embed-rss-feed/']
        w = open(os.path.join(out, 'embed-rss-feed', 'de', 'index.html'), encoding='utf-8').read()
        assert 'noindex' in w and 'Content-Security-Policy' in w
        assert 'Markt heute' in w and 'Ueberblick gross' not in w and 'Ueberblick klein' not in w
        print('3 Tests gruen')
    finally:
        shutil.rmtree(out)

if __name__ == '__main__':
    main()
