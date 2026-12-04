"""Contract checks for the FA daily PDF master and final colophon."""
import base64
from datetime import datetime, timezone
from html import escape
import re
import unittest

import report

class MasterPageTest(unittest.TestCase):
    def test_branding_imprint_and_berlin_issue_date(self):
        # Berlin is one calendar day ahead at this UTC year boundary.
        cutoff = datetime(2026, 12, 31, 23, 8, tzinfo=timezone.utc)
        html = report.build([], [], {}, [], cutoff, str, str, lambda _:'', escape,
                            'Yahoo Finance', '<svg><path d="M0 0 L1 1"/></svg>', lambda _:cutoff)
        for marker in ('@top-left', '@top-right', '@bottom-left', '@bottom-right',
                       'finanzadjust', 'Ausgabe Nr. FA-20270101 · 01.01.2027',
                       '© 2027, finanzadjust Media Group', 'counter(page)', 'counter(pages)',
                       '01.01.2027, 00:08 Uhr (CET)', 'Inhaltlich verantwortlich',
                       'https://www.finanz-adjust.de/impressum/'):
            self.assertIn(marker, html)
        self.assertIn(b'<path', base64.b64decode(re.search(r'data:image/svg\+xml;base64,([^"]+)', html)[1]))
        self.assertEqual(html.count('class="pg last"'), 1)
        self.assertIn('Impressum &amp; Redaktionsschluss', html.split('class="pg last"')[1])
if __name__ == '__main__':
    unittest.main()
