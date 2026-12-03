from datetime import datetime, timedelta
import math
import unittest

from fa_snapshot import (
    BERLIN, NEW_YORK, browser_freshness_script, heatmap_html, mover_cohorts,
    movers_html, quote_label, quote_label_html,
)

NOW = datetime(2026, 12, 3, 21, 0, tzinfo=BERLIN)


def quote(sym, minutes=0, **changes):
    q = dict(sym=sym, name=sym, grp="US", cur="USD", src="Yahoo Finance",
             timestamp=(NOW - timedelta(minutes=minutes)).timestamp(),
             price=102, pct=2)
    q.update(changes)
    return q


def stocks(*entries):
    return [dict(ticker=t, exchange=e, currency="EUR" if e == "Xetra" else "USD")
            for t, e in entries]


class SnapshotTests(unittest.TestCase):
    def test_quote_timestamp_not_fetch_timestamp(self):
        for t in (None, '', math.nan, math.inf, NOW.timestamp() + 301, -1, True):
            with self.subTest(t=t):
                q = quote('A', timestamp=t, fetched_at=NOW.timestamp())
                self.assertEqual(quote_label(q, NOW), 'Kurszeit nicht ausgewiesen')
                self.assertNotIn('<time', quote_label_html(q, NOW))

    def test_label_thresholds_and_explicit_machine_readable_times(self):
        self.assertIn('älter als 36 h', quote_label(quote('A', minutes=36 * 60 + 1), NOW))
        self.assertIn('älter als 6 h', quote_label(quote('B', minutes=6 * 60 + 1, grp='Krypto'), NOW))
        self.assertNotIn('älter', quote_label(quote('C', minutes=6 * 60 + 1), NOW))
        self.assertIn('data-age-hours="6" hidden', quote_label_html(quote('B', grp='Krypto'), NOW))
        self.assertNotIn(' hidden', quote_label_html(quote('B', minutes=6 * 60 + 1, grp='Krypto'), NOW))
        self.assertIn('datetime="2026-12-03T20:00:00+00:00"', quote_label_html(quote('C'), NOW))

    def test_rank_partitions_listing_not_legacy_grp(self):
        defs = stocks(('A', 'Nasdaq'), ('B', 'Nasdaq'), ('C', 'Nasdaq'),
                      ('D', 'Xetra'), ('E', 'Xetra'), ('F', 'Xetra'),
                      ('G', 'NYSE'), ('H', 'NYSE'), ('I', 'NYSE'))
        rows = [quote('A'), quote('B', 80), quote('C', 90),
                quote('D.DE', cur='EUR'), quote('E', 50, cur='EUR'), quote('F', 60, cur='EUR'),
                quote('G'), quote('H', 50), quote('I', 60)]
        rs = mover_cohorts(rows, NOW, stocks=defs)
        self.assertEqual([x.exchange for x in rs], ['Xetra', 'Nasdaq', 'NYSE'])
        self.assertEqual([len(x.rows) for x in rs], [3, 3, 3])
        self.assertEqual([x.currency for x in rs], ['EUR', 'USD', 'USD'])

    def test_reject_stale_nonfinite_inconsistent_source_and_currency(self):
        defs = stocks(*[(c, 'Nasdaq') for c in 'ABCDEFGHIJKLMN'])
        rows = [quote('A'), quote('B', 89), quote('C', 90), quote('D', 91),
                quote('E', 1300), quote('F', pct=math.nan), quote('G', price=math.inf),
                quote('H', previous_close=100, pct=25), quote('I', cur='EUR'),
                quote('J', src='Twelve Data'), quote('K', grp='Krypto'),
                quote('L', exchange='NYSE'), quote('M', timestamp=None), quote('N', pct=-101),
                quote('A', 1, pct=23)]
        [group] = mover_cohorts(rows, NOW, stocks=defs)
        self.assertEqual([(r['sym'], r['pct']) for r in group.rows], [('A', 2), ('B', 2), ('C', 2)])
        self.assertEqual(group.source, 'Yahoo Finance')
        self.assertIn('Kurszeiten 19:30 bis 03.12.2026 21:00', group.label())

    def test_denser_but_old_provider_batch_does_not_override_recent_cohort(self):
        defs = stocks(*[(c, 'Nasdaq') for c in 'ABCDEFG'])
        rows = [quote(c) for c in 'ABC'] + [quote(c, 150, src='Twelve Data') for c in 'DEFG']
        [group] = mover_cohorts(rows, NOW, stocks=defs)
        self.assertEqual(group.source, 'Yahoo Finance')
        self.assertEqual([r['sym'] for r in group.rows], list('ABC'))

    def test_yesterday_ny_is_excluded_today_but_berlin_midnight_not_ny_midnight(self):
        defs = stocks(*[(c, 'Nasdaq') for c in 'ABC'])
        ny = datetime(2026, 12, 3, 23, 55, tzinfo=NEW_YORK)
        rows = [quote(c, timestamp=(ny-timedelta(minutes=2)).timestamp()) for c in 'ABC']
        self.assertEqual(len(mover_cohorts(rows, ny.astimezone(BERLIN), stocks=defs)), 1)
        self.assertEqual(mover_cohorts(rows, ny+timedelta(minutes=10), stocks=defs), [])

    def test_ambiguity_and_small_cohort_are_excluded(self):
        defs = stocks(('A','Nasdaq'), ('A','NYSE'), ('B','Nasdaq'), ('C','Nasdaq'))
        self.assertEqual(mover_cohorts([quote(c) for c in 'ABC'], NOW, stocks=defs), [])

    def test_render_explicit_empty_state(self):
        self.assertIn('nicht genug zeitlich vergleichbare Kurse', movers_html([], NOW, stocks=[]))
        self.assertIn('<h1>Aktien-Heatmap</h1>', heatmap_html([], NOW, stocks=[]))

    def test_render_groups_do_not_include_previous_dates_and_have_client_expiry(self):
        defs = stocks(*[(c, 'Nasdaq') for c in 'ABCD'])
        rows = [quote('A', name='<Alpha>'), quote('B', pct=-1), quote('C', pct=0),
                quote('D', 2000, name='Stale-D', pct=70)]
        rendered = movers_html(rows, NOW, stocks=defs)
        self.assertIn('&lt;Alpha&gt;', rendered)
        self.assertIn('data-fa-cohort-until', rendered)
        self.assertIn('data-fa-expired-msg hidden', rendered)
        self.assertIn('Nasdaq', rendered)
        self.assertNotIn('Stale-D', rendered)
        self.assertIn('data-fa-quote-stale', browser_freshness_script())


if __name__ == '__main__':
    unittest.main()
