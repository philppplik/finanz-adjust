"""Regression: the immutable PDF must not rank old/mixed market quotes together."""
from datetime import datetime, timedelta, timezone
from html import escape
from importlib import util
import unittest
from unittest.mock import patch

import report

NOW = datetime(2026, 12, 3, 17, tzinfo=timezone.utc)

def quote(sym, name, pct, currency, venue, minutes=0, source='Yahoo Finance'):
    return {'sym': sym, 'name': name, 'grp': 'US' if currency=='USD' else 'DE', 'cur': currency,
            'price': 100, 'chg': pct, 'pct': pct, 'hist': [100, 103, 100], 'src': source,
            'timestamp': (NOW - timedelta(minutes=minutes)).timestamp(), 'exchange': venue}

def render(rows):
    with patch.object(report.V, 'universe', side_effect=lambda q:q):
        return report.build(rows, [], {}, [], NOW, lambda x, d=2: f'{x:.{d}f}',
                            lambda x: f'{x:+.2f}', lambda x: 'up' if x>=0 else 'dn',
                            lambda s: escape(str(s)), 'Yahoo Finance', '', lambda _: NOW)

class ReportCohorts(unittest.TestCase):
    def test_venues_use_their_own_ranking_and_exclude_stale(self):
        rows = [quote('AAPL','Apple probe', 3, 'USD', 'Nasdaq'),
                quote('AMZN','Amazon probe',-4, 'USD','Nasdaq'),
                quote('MSFT','Microsoft probe', 0, 'USD','Nasdaq'),
                quote('NVDA','StaleNasdaq probe',90, 'USD','Nasdaq', 130),
                quote('GOOG','OtherFeed probe',91, 'USD','Nasdaq', 0, 'Twelve Data'),
                quote('SAP.DE','SAP probe', 1,'EUR','Xetra'),
                quote('BMW.DE','BMW probe', -2,'EUR','Xetra'),
                quote('SIE.DE','Siemens probe', 0,'EUR','Xetra'),
                quote('BAS.DE','Yesterday probe',80,'EUR','Xetra', 1440)]
        p = render(rows)
        self.assertIn('Aktien: Xetra',p); self.assertIn('Aktien: Nasdaq',p)
        self.assertIn('USD · Yahoo Finance · Kurszeiten',p); self.assertIn('EUR · Yahoo Finance · Kurszeiten',p)
        xetra, nasdaq = p.split('Aktien: Xetra',1)[1].split('Aktien: Nasdaq',1)
        self.assertIn('SAP probe',xetra); self.assertNotIn('Apple probe',xetra)
        self.assertIn('Apple probe',nasdaq); self.assertNotIn('SAP probe',nasdaq)
        for word in ('StaleNasdaq probe','OtherFeed probe','Yesterday probe','Top-Aktien des Tages'):
            self.assertNotIn(word,p)
        self.assertIn('Kurszeit: 03.12.2026 18:00', p)
        self.assertIn('Maximal 90 Minuten',p)

    def test_insufficient_quotes_do_not_produce_top_list(self):
        p = render([quote('AAPL','Thin probe',55,'USD','Nasdaq')])
        self.assertIn('Daher zeigen wir keine Rangliste.',p)
        self.assertIn('Rohstoffe, Devisen und Krypto',p)
        self.assertNotIn('Thin probe',p)
        self.assertNotIn('Stärkste Anstiege der Gruppe',p)

    def test_stale_index_is_marked_not_ranked(self):
        stale_index = quote('^GDAXI','Older index',3,'EUR','Xetra', minutes=37*60)
        stale_index['grp']='Index'
        p = render([stale_index])
        self.assertIn('Older index',p)
        self.assertIn('älter als 36 h (letzter bekannter Kurs)',p)

if __name__ == '__main__':
    unittest.main()
