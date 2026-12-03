"""Static markup checks; browser behavior is exercised separately."""
import json
import re
import unittest
from fa_watchlist import PATH, build_watchlist, button


class WatchlistMarkupTest(unittest.TestCase):
    def setUp(self):
        self.stock = {'slug':'apple', 'name':'Apple "Inc."', 'ticker':'AAPL', 'exchange':'Nasdaq'}

    def test_button_accessible_and_hidden_without_javascript(self):
        html = button(self.stock, full=True)
        for part in ('type="button"', ' hidden ', 'aria-pressed="false"',
                     'aria-label="Apple &quot;Inc.&quot; merken"', 'data-fa-watch-toggle="apple"', 'aria-hidden="true"'):
            self.assertIn(part, html)

    def test_static_catalog_has_only_display_fields_and_escapes_script_end(self):
        writes = {}
        def render(path, title, description, body, **kwargs):
            writes[path] = body
            return path
        urls = []
        stock = {**self.stock, 'name':'</script><script>NO</script>', 'private':'should not be emitted'}
        build_watchlist(render, urls, [stock])
        self.assertEqual(urls, [PATH])
        body = writes[PATH]
        self.assertNotIn(stock['name'], body)
        self.assertNotIn(stock['private'], body)
        encoded = re.search(r'<script type="application/json" id="fa-watch-catalog">(.*?)</script>', body).group(1)
        self.assertEqual(json.loads(encoded), {'apple':[stock['name'],'AAPL','Nasdaq']})
        self.assertIn('<noscript>', body)
        self.assertIn('role="status"', body)


if __name__ == '__main__':
    unittest.main()
