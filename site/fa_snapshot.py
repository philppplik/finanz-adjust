"""Public market snapshot rules. Times are quote times, never build/receipt times."""
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from html import escape
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
NEW_YORK = ZoneInfo("America/New_York")
MARKETS = {
    "Xetra": ("EUR", BERLIN),
    "Nasdaq": ("USD", NEW_YORK),
    "NYSE": ("USD", NEW_YORK),
}
SOURCES = {"Twelve Data", "Yahoo Finance"}
RANK_WINDOW_SECONDS = 90 * 60
MIN_COHORT = 3
FILE = Path(__file__).with_name("stocks.json")


def _number(value):
    if isinstance(value, bool):
        return None
    try:
        n = float(value)
        return n if math.isfinite(n) else None
    except (ValueError, TypeError, OverflowError):
        return None


def _clock(now):
    if now is None:
        return datetime.now(timezone.utc).timestamp()
    if isinstance(now, datetime):
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("now must be timezone aware")
        return now.timestamp()
    t = _number(now)
    if t is None or t <= 0:
        raise ValueError("invalid now timestamp")
    return t


def _time(quote, now):
    t = _number(quote.get("timestamp"))
    # A small upstream clock skew is acceptable; never use fetched_at.
    return int(t) if t is not None and 1 <= t <= now + 300 else None


def _fmt(t, zone=BERLIN, fmt="%d.%m.%Y %H:%M %Z"):
    return datetime.fromtimestamp(t, zone).strftime(fmt)


def max_age_hours(quote):
    # Not an exchange calendar or data provider delay claim.
    return 6 if quote.get("grp") == "Krypto" else 36


def quote_label(quote, now=None):
    """Render a timestamp and expose excessive age or unknown quote time."""
    current = _clock(now)
    t = _time(quote, current)
    if t is None:
        return "Kurszeit nicht ausgewiesen"
    hours = max_age_hours(quote)
    suffix = f" · älter als {hours} h (letzter bekannter Kurs)" if current - t > hours * 3600 else ""
    return "Kurszeit: " + _fmt(t) + suffix


def quote_label_html(quote, now=None):
    """As quote_label, with machine-readable time for optional client age updates."""
    current = _clock(now)
    t = _time(quote, current)
    if t is None:
        return escape(quote_label(quote, current))
    hours = max_age_hours(quote)
    dt = datetime.fromtimestamp(t, timezone.utc).isoformat()
    warning = f" · älter als {hours} h (letzter bekannter Kurs)"
    hidden = " hidden" if current - t <= hours * 3600 else ""
    return (f'<time datetime="{dt}">Kurszeit: {escape(_fmt(t))}</time>'
            f'<span data-fa-quote-stale data-quote-at="{t}" data-age-hours="{hours}"{hidden}>{warning}</span>')


def _stock_map(stocks):
    if stocks is None:
        try:
            stocks = json.loads(FILE.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            stocks = []
    # Market reference uses validated listing metadata, not report_visuals'
    # synthesized grp="US". Treat ambiguous listings as ineligible.
    m = defaultdict(set)
    for row in stocks:
        if not isinstance(row, Mapping):
            continue
        ticker = str(row.get("ticker") or "").upper()
        exchange, currency = row.get("exchange"), row.get("currency")
        if ticker and exchange in MARKETS and currency == MARKETS[exchange][0]:
            m[(ticker, currency)].add(exchange)
    return {k: next(iter(v)) for k, v in m.items() if len(v) == 1}


def _listed_symbol(s):
    sym = str(s or "").strip().upper()
    return sym.removesuffix(".DE")


@dataclass(frozen=True)
class RankedCohort:
    exchange: str
    currency: str
    source: str
    oldest: int
    newest: int
    rows: tuple

    def label(self):
        newest = _fmt(self.newest)
        span = newest if self.oldest == self.newest else _fmt(self.oldest, fmt="%H:%M") + " bis " + newest
        return f"{len(self.rows)} Titel · {self.currency} · {self.source} · Kurszeiten {span}"


def mover_cohorts(rows, now=None, *, stocks=None):
    """One comparable cohort per venue, for that venue's current local date.

    Rows use report_visuals.universe() or the primary quote-list shape:
    sym/name/cur/price/pct/src/timestamp. Explicit exchange, when supplied,
    cannot disagree with listing metadata. At most 90 minutes between quotes,
    one provider and currency, valid data, and no fabricated fallback periods.
    """
    now = _clock(now)
    listings = _stock_map(stocks)
    by_group = defaultdict(dict)
    for raw in rows:
        if not isinstance(raw, Mapping):
            continue
        ticker = _listed_symbol(raw.get("sym"))
        currency = raw.get("cur")
        source = raw.get("src")
        exchange = listings.get((ticker, currency))
        if (not exchange or source not in SOURCES or
                (raw.get("exchange") not in (None, "", exchange)) or
                (raw.get("grp") not in ("DE", "US"))):
            continue
        ts = _time(raw, now)
        price, pct = _number(raw.get("price")), _number(raw.get("pct"))
        if ts is None or price is None or price <= 0 or pct is None or pct < -100:
            continue
        zone = MARKETS[exchange][1]
        if datetime.fromtimestamp(ts, zone).date() != datetime.fromtimestamp(now, zone).date() or now - ts > 36 * 3600:
            continue
        previous_close = _number(raw.get("previous_close"))
        if previous_close is not None and previous_close > 0:
            implied = (price / previous_close - 1) * 100
            if abs(implied - pct) > .05:
                continue
        group = by_group[exchange, currency, source]
        if ticker in group and group[ticker]["timestamp"] >= ts:
            continue
        group[ticker] = dict(raw, pct=pct, price=price, timestamp=ts)
    venue_latest = {}
    for (exchange, _, _), group in by_group.items():
        venue_latest[exchange] = max(venue_latest.get(exchange, 0), *(row["timestamp"] for row in group.values()))
    by_venue = defaultdict(list)
    for (exchange, currency, source), group in by_group.items():
        # Anchor across available providers at this venue. A larger but
        # several-hours-old batch must not win over current venue quotations.
        nearby = tuple(row for row in group.values() if
                       venue_latest[exchange] - row["timestamp"] <= RANK_WINDOW_SECONDS)
        if len(nearby) >= MIN_COHORT:
            oldest = min(row["timestamp"] for row in nearby)
            newest = max(row["timestamp"] for row in nearby)
            by_venue[exchange].append(RankedCohort(exchange, currency, source, oldest, newest, nearby))
    # Prefer the largest closely timed sample, then the freshest.
    return [max(by_venue[e], key=lambda c: (len(c.rows), c.newest, c.source))
            for e in MARKETS if by_venue[e]]


_CONTEXT = ("Je Handelsplatz, Währung und Datenanbieter; höchstens 90 Minuten Abstand zur jüngsten verfügbaren Kurszeit am Handelsplatz. "
            "Nur Titel des lokalen Börsendatums beim Seitenaufbau. Kein vollständiger Marktüberblick "
            "und keine Empfehlung.")
_EMPTY = "Für dieses Börsendatum liegen nicht genug zeitlich vergleichbare Kurse vor."


def _panel(c, now):
    # Static quotes always retain the actual dated provider timestamp.
    expires = datetime.fromtimestamp(now, MARKETS[c.exchange][1])
    # At local midnight the old cohort is no longer 'heute'. Keep the exact
    # published times visible in history; client hides the current-day ranking.
    midnight = expires.replace(hour=0, minute=0, second=0, microsecond=0)
    until = int((midnight + timedelta(days=1)).timestamp())
    return (f'<section class="mv-exchange"><h3>{escape(c.exchange)}</h3>'
            f'<p class="mv-note">{escape(c.label())}</p><div data-fa-cohort-until="{until}">')


def _render(rows, now, stocks, heatmap=False):
    import market_visuals as mv
    current = _clock(now)
    groups = mover_cohorts(rows, current, stocks=stocks)
    blocks = []
    for c in groups:
        body = mv.breadth(c.rows) + (mv.heat_tiles(c.rows) if heatmap else mv.movers(c.rows))
        blocks.append(_panel(c, current) + body + '</div><p class="mv-note" data-fa-expired-msg hidden>'
                      'Dieser Stand ist vom vorigen lokalen Börsendatum. Neue vergleichbare Kurse sind noch nicht veröffentlicht.'
                      '</p></section>')
    return (mv.LINK + '<div class="mv-home"><h2>' + ('Vergleichbare Kursstände' if heatmap else 'Bewegungen nach Handelsplatz') +
            '</h2><p class="mv-note">' + _CONTEXT + '</p>' + ("".join(blocks) or '<p class="mv-note">' + _EMPTY + '</p>') +
            ('' if heatmap else '<p class="mv-note"><a href="/heatmap/">Zur Aktien-Heatmap →</a></p>') + '</div>')


def movers_html(rows, now=None, *, stocks=None):
    return _render(rows, now, stocks)


def heatmap_html(rows, now=None, *, stocks=None):
    return ('<div class="w"><div class="hero" style="grid-template-columns:1fr"><div class="hl">'
            '<h1>Aktien-Heatmap</h1><p>Tagesveränderungen je vergleichbarem Handelsplatz. '
            'Keine Echtzeitdaten.</p></div></div>' + _render(rows, now, stocks, heatmap=True) + '</div>')


def browser_freshness_script():
    """Optional: expiry for already-published HTML when another build is delayed."""
    return """<script>(function(){function refresh(){
var now=Date.now()/1000;
document.querySelectorAll('[data-fa-quote-stale]').forEach(function(n){
if(now-Number(n.dataset.quoteAt)>3600*Number(n.dataset.ageHours))n.hidden=false;
});
document.querySelectorAll('[data-fa-cohort-until]').forEach(function(n){
if(now<Number(n.dataset.faCohortUntil))return;
n.hidden=true;var note=n.nextElementSibling;if(note&&note.hasAttribute('data-fa-expired-msg'))note.hidden=false;
});}
refresh();addEventListener('pageshow',refresh);addEventListener('focus',refresh);
})();</script>"""
