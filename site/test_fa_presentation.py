from datetime import datetime
import unittest
from fa_home import render
from fa_funnel import landing
from fa_presentation import without_eyebrows

class DesignTest(unittest.TestCase):
    def test_home_hero_starts_with_heading_and_preserves_actions(self):
        html = render([], lambda x: datetime.now(), [], str, str, str, str, campaign=True)
        hero = html.split('<section class="fah-hero"')[1].split('</section>')[0]
        self.assertIn('fah-title', hero)
        self.assertIn('Marktüberblick lesen', hero)
        self.assertIn('Finanzrechner öffnen', hero)
        for marker in ('fah-eyebrow', 'Datenquellen ansehen', 'So arbeitet FA', 'Keine Anlageberatung'):
            self.assertNotIn(marker, hero)

    def test_funnel_keeps_free_pdf_calculator_and_legal(self):
        html = landing()
        self.assertNotIn('fk-tag', html)
        self.assertIn('/downloads/fa-funnel-etf-kostencheck.pdf', html)
        self.assertIn('feeB=0.6', html)
        self.assertIn('/risikohinweis/', html)
        self.assertIn('/newsletter/', html)

    def test_legacy_overlines_but_not_legal_headings_or_labels(self):
        body = ('<p class="rl-tag">Dekoration</p><span class="fa-tag">Themenwort</span>'
                '<h2>Worum es geht</h2><p class="stock-note">Kurs aus älterem Cache.</p>'
                '<span class="fa-label">Werbung</span><label>Suchbegriff</label>'
                '<a href="/risikohinweis/">Risikohinweis</a>')
        cleaned = without_eyebrows(body)
        self.assertNotIn('Dekoration', cleaned)
        self.assertNotIn('Themenwort', cleaned)
        for text in ('Worum es geht', 'Kurs aus älterem Cache.', 'Werbung', 'Suchbegriff', 'Risikohinweis'):
            self.assertIn(text, cleaned)
