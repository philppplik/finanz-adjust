"""FA web hierarchy: start with headings, not decorative labels above them."""
from pathlib import Path
import re

# The shared shell also serves historically separate generators.
# Remove plain decorative overlines only, never semantic headings, data, links,
# inline controls, topic filters, or sponsored-content disclosures.
_OVERLINES = frozenset({
    'about-eyebrow', 'calc-kicker', 'fah-eyebrow', 'fak-kicker', 'fanl-kicker',
    'fa-watch-eyebrow', 'fk-tag', 'gl-kicker', 'ln-kicker', 'lp-kicker',
    'nd-kicker', 'news-kicker', 'stock-kicker', 'fa-tag', 'rl-tag',
})
_PLAIN_LABEL = re.compile(r'<(?P<tag>p|span) class="(?P<classes>[\w -]+)">[^<]*</(?P=tag)>')
def without_eyebrows(body):
    return _PLAIN_LABEL.sub(lambda m: '' if _OVERLINES.intersection(m['classes'].split()) else m[0], body)


def clean_output(out):
    """Apply the editorial design rule after all page/section generators."""
    for path in Path(out).rglob("*.html"):
        before = path.read_text(encoding="utf-8")
        after = without_eyebrows(before)
        if after != before:
            path.write_text(after, encoding="utf-8")
