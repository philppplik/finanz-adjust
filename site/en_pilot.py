#!/usr/bin/env python3
"""English pilot (/en/) for finanz adjust: a few evergreen explainers, translated by hand,
subdirectory + hreflang, own sitemap and feed. Mirrors the IW/KIFB pilots.
Runs at the end of site/build.py. Stdlib only. Only German pages that have an English
counterpart get hreflang; nothing is auto-translated and nothing else changes."""
import json, re, glob, os, datetime, email.utils, html
from pathlib import Path
E = lambda s: html.escape(str(s), quote=True)
def main(OUT, BASE):
    from ad_slots import LOADER, slot, with_inline_slot
    out = Path(OUT)
    arts = []
    for f in sorted(glob.glob(str(Path(__file__).resolve().parent.parent / 'content/en/articles/*.json'))):
        a = json.load(open(f))
        if a.get('slug') and a.get('de_slug') and a.get('title') and a.get('body'):
            arts.append(a)
    if not arts:
        print('en pilot: no articles')
        return
    template = (out / 'impressum/index.html').read_text()
    i = template.index('<main id="inhalt"')
    j = template.index('</main>', i)
    top, foot = template[:i], template[j:]
    def fix_top(title, desc, url, ld, de):
        h = top.replace('<html lang="de"', '<html lang="en"', 1)
        h = re.sub(r'<title>.*?</title>', '<title>' + E(title + ' | finanz adjust') + '</title>', h, flags=re.S)
        h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
        h = re.sub(r'<meta (?:name="description"|property="og:[^"]*"|name="twitter:[^"]*")[^>]*>', '', h)
        h = re.sub(r'<link rel="canonical"[^>]*>', '', h)
        h = h.replace('<link rel="alternate" type="application/rss+xml" title="finanz adjust" href="/feed.xml">',
                      '<link rel="alternate" type="application/rss+xml" title="finanz adjust (English)" href="/en/feed.xml">', 1)
        ldj = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
        alt = ('<link rel="alternate" hreflang="de" href="%s"><link rel="alternate" hreflang="en" href="%s">'
               '<link rel="alternate" hreflang="x-default" href="%s">' % (BASE + de, BASE + url, BASE + de)) if de else ''
        x = ('<meta name="description" content="%s"><link rel="canonical" href="%s"><meta property="og:title" content="%s">'
             '<meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:type" content="article">'
             '<meta property="og:site_name" content="finanz adjust"><meta property="og:locale" content="en_US">%s'
             '<script type="application/ld+json">%s</script>' % (E(desc), BASE + url, E(title), E(desc), BASE + url, alt, ldj))
        return h.replace('</head>', x + '</head>')
    def write(p, title, desc, inner, ld, de):
        t = out / (p.strip('/') + '/index.html'); t.parent.mkdir(parents=True, exist_ok=True)
        t.write_text(fix_top(title, desc, p, ld, de) + '<main id="inhalt" tabindex="-1">' + inner + foot)
    made = []
    for a in arts:
        p = '/en/artikel/%s/' % a['slug']; de = '/artikel/%s/' % a['de_slug']
        dt = datetime.datetime.fromisoformat(a['date'])
        dstr = dt.strftime('%B %-d, %Y')
        img = ''
        if a.get('image'):
            img = '<figure class="artimg"><img src="%s" alt="%s" width="1600" height="900" loading="lazy"></figure>' % (E(a['image']), E(a['title']))
        faq = ''
        if a.get('faq'):
            faq = ('<div class="faq"><h2>Frequently asked questions</h2>'
                   + ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(f['q']), E(f['a'])) for f in a['faq']) + '</div>')
        src = ''
        if a.get('sources'):
            src = ('<div class="srcl"><b>Sources:</b> '
                   + ' · '.join('<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (E(s['url']), E(s['title'])) for s in a['sources']) + '</div>')
        inner = (('<nav class="crumbs" aria-label="Breadcrumb"><a href="/en/">English pilot</a> › <span>%s</span></nav>'
                 '<div class="art"><h1>%s</h1><div class="by">By the <b>FA editorial team</b> · %s · created with AI assistance, editorially reviewed '
                 '· <a href="%s" hreflang="de" lang="de">Deutsche Version</a> <span class="badge">%s</span></div>%s'
                 '<div data-ad-slot="top"></div><div class="body">%s</div>%s%s' + slot('bottom') + '</div>' + LOADER)
                 % (E(a['title']), E(a['title']), dstr, de, E(a.get('section', 'Article')), img, with_inline_slot(a['body']), faq, src))
        ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'], 'description': a.get('description', ''),
               'datePublished': dt.isoformat(), 'dateModified': dt.isoformat(), 'inLanguage': 'en',
               'mainEntityOfPage': BASE + p, 'translationOfWork': BASE + de,
               'author': {'@type': 'Organization', 'name': 'FA Redaktion', 'url': BASE + '/redaktion/'},
               **({'image': [BASE + a['image']]} if a.get('image') else {}),
               'publisher': {'@type': 'NewsMediaOrganization', 'name': 'finanz adjust', 'url': BASE}}]
        if a.get('faq'):
            ld.append({'@context': 'https://schema.org', '@type': 'FAQPage',
                       'mainEntity': [{'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in a['faq']]})
        write(p, a['title'], a.get('description', a['title']), inner, ld, de)
        made.append((a, p, de, dt))
        # German counterpart: hreflang + visible link (re-injected every build; build.py re-renders the German pages).
        df = out / ('artikel/%s/index.html' % a['de_slug'])
        if df.exists():
            s = df.read_text()
            if 'hreflang="en"' not in s:
                alt = ('<link rel="alternate" hreflang="de" href="%s"><link rel="alternate" hreflang="en" href="%s">'
                       '<link rel="alternate" hreflang="x-default" href="%s">' % (BASE + de, BASE + p, BASE + de))
                s = s.replace('</head>', alt + '</head>', 1)
                s = s.replace('<div class="art"><h1>', '<p style="font-size:13px;color:#64748b;margin:10px 0 0">'
                              '<a href="%s" hreflang="en" lang="en">English version</a></p><div class="art"><h1>' % p, 1)
                df.write_text(s)
    # Hub
    cards = ''.join('<li><a href="%s">%s</a><div class="m">%s · FA editorial team</div></li>'
                    % (p, E(a['title']), dt.strftime('%B %-d, %Y')) for a, p, de, dt in made)
    hub = ('<div class="w"><div class="hero" style="grid-template-columns:1fr"><div class="hl"><h1>finanz adjust in English</h1>'
           '<p>A small English selection of our German finance explainers. Each article is a translated and checked edition of the '
           'German original, with sources and without investment advice. The rest of the site is in German.</p></div></div>'
           '<div class="pn"><ul class="pnl">%s</ul></div>'
           '<p style="font-size:13px;color:#64748b"><a href="/artikel/" hreflang="de" lang="de">All articles (German)</a> · '
           '<a href="/en/feed.xml">RSS feed (English)</a></p></div>' % cards)
    write('/en/', 'finanz adjust in English', 'A small English selection of finanz adjust explainers with sources.', hub,
          {'@context': 'https://schema.org', '@type': 'CollectionPage', 'inLanguage': 'en', 'name': 'finanz adjust in English', 'url': BASE + '/en/'}, None)
    # Own sitemap + feed for /en/.
    (out / 'en').mkdir(exist_ok=True)
    rev = datetime.date.today().isoformat()
    (out / 'en/sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                        + ''.join('<url><loc>%s/en/</loc><lastmod>%s</lastmod></url>' % (BASE, rev))
                                        + ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (BASE, p, dt.date().isoformat()) for a, p, de, dt in made)
                                        + '</urlset>')
    items = ''.join('<item><title>%s</title><link>%s</link><guid>%s</guid><description>%s</description><pubDate>%s</pubDate></item>'
                    % (E(a['title']), BASE + p, BASE + p, E(a.get('description', '')), email.utils.format_datetime(dt)) for a, p, de, dt in made)
    (out / 'en/feed.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>finanz adjust (English)</title>'
                                     '<link>%s/en/</link><description>English pilot: selected finance explainers with sources.</description>'
                                     '<language>en</language>%s</channel></rss>' % (BASE, items))
    rb = out / 'robots.txt'
    if rb.exists():
        r = rb.read_text()
        if '/en/sitemap.xml' not in r:
            rb.write_text(r.rstrip('\n') + '\nSitemap: %s/en/sitemap.xml\n' % BASE)
    lp = out / 'llms.txt'
    if lp.exists():
        s = lp.read_text()
        if '## English pilot' not in s:
            s = s.rstrip('\n') + ('\n\n## English pilot\n\n- [finanz adjust in English](%s/en/): selected English editions of German finance explainers\n'
                                  '- [English RSS feed](%s/en/feed.xml): updates to the English pages\n') % (BASE, BASE)
            for a, p, de, dt in made:
                s += '- [%s](%s%s): %s\n' % (a['title'].replace('[', '(').replace(']', ')'), BASE, p, a.get('description', '').replace('\n', ' '))
            lp.write_text(s)
    print('en pilot: %d articles + hub' % len(made))
