import datetime as dt
import unittest
from fa_home import render, archive_body, news_path

class FrontDoorTests(unittest.TestCase):
    def test_only_one_edition_per_day_and_metadata_escaped(self):
        def adate(item):
            return dt.datetime.fromisoformat(item['date'])
        out = render([
            {'slug':'abend-1','title':'<source>', 'date':'2026-12-03'},
            {'slug':'morgen-1','title':'older duplicate','date':'2026-12-03'},
            {'slug':'abend-2','title':'Before','date':'2026-12-02'},
            {'slug':'"><script','title':'invalid','date':'2026-12-01'}],
            adate, [], lambda q: '', str, str, lambda q: '/maerkte/', campaign=True, watchlist=True)
        self.assertIn('&lt;source&gt;',out)
        self.assertNotIn('older duplicate',out)
        self.assertNotIn('invalid',out)
        for link in ['#marktbriefing','/rechner/sparplan/','/etf-kostencheck/','/berichte/','/newsletter/','/watchlist/']:
            self.assertIn(f'href="{link}"',out)
    def test_hero_keeps_copy_and_indices_in_separate_grid_cells(self):
        out = render([], lambda a: None, [], str, str, str, str)
        self.assertRegex(out, r'</a></div>\s*</div><div class="fah-market-stage">')
        self.assertIn('class="fah-aurora" viewBox=', out)
        self.assertIn('aria-hidden="true" focusable="false"', out)
        self.assertIn('</g></svg><aside class="fah-terminal"', out)
        self.assertIn('Versteh, was die Märkte bewegt.</h1>', out)
        self.assertNotIn('Kein Echtzeitfeed', out)

    def test_news_page_navigation_and_single_archive(self):
        self.assertEqual(news_path(1),'/nachrichten/')
        self.assertEqual(news_path(2),'/nachrichten/seite-2/')
        self.assertIn('href="/nachrichten/"',archive_body(2,89,[{}]*29,'cards'))
        self.assertNotIn('Ältere Meldungen',archive_body(2,89,[{}]*29,'cards'))
        self.assertIn('href="/nachrichten/seite-2/"',archive_body(1,89,[{}]*60,'cards'))

if __name__ == '__main__':
    unittest.main()
