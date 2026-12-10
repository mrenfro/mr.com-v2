#!/usr/bin/env python3
"""Build the Notes section of mattrenfro.com from Markdown files.

Run from anywhere:  python3 tools/build_notes.py

Reads   content/notes/*.md     (files starting with _ and README.md are skipped)
Writes  notes/index.json       list used by the home page (always written; [] when empty)
        notes/index.html       all-notes page          (only when there are notes)
        notes/<slug>/index.html  one page per note
        notes/feed.xml         RSS feed                (only when there are notes)
        sitemap.xml            home page + notes

Each note starts with a small header:

    ---
    title: My note title
    date: 2026-12-09
    summary: One sentence shown on the cards and in search results.
    tags: Salesforce, Flows
    draft: true          (optional; draft notes are not published)
    ---

Uses only the Python standard library.
"""
import datetime
import email.utils
import html
import json
import math
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'content' / 'notes'
OUT = ROOT / 'notes'
SITE = 'https://mattrenfro.com'
AUTHOR = 'Matt Renfro'
INDEX_HTML = ROOT / 'index.html'


# ---------------------------------------------------------------- markdown
def safe_url(url):
    u = url.strip()
    if re.match(r'^(https?://|mailto:|/|#|\.{0,2}/|[\w-]+(/|\.|$))', u, re.I) and not re.match(r'^\s*(javascript|data|vbscript):', u, re.I):
        return u
    return '#'


def inline(text):
    stash = []

    def keep(fragment):
        stash.append(fragment)
        return '\x00%d\x00' % (len(stash) - 1)

    s = html.escape(text, quote=False)
    s = re.sub(r'`([^`]+)`', lambda m: keep('<code>%s</code>' % m.group(1)), s)
    s = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)',
               lambda m: keep('<img src="%s" alt="%s" loading="lazy">' % (html.escape(safe_url(html.unescape(m.group(2)))), html.escape(html.unescape(m.group(1))))), s)

    def link(m):
        href = safe_url(html.unescape(m.group(2)))
        ext = ' target="_blank" rel="noopener noreferrer"' if re.match(r'^https?://', href, re.I) else ''
        return keep('<a href="%s"%s>%s</a>' % (html.escape(href), ext, m.group(1)))

    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])', r'<em>\1</em>', s)
    s = re.sub(r'\x00(\d+)\x00', lambda m: stash[int(m.group(1))], s)
    return s


def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-') or 'section'


def render(md):
    lines = md.replace('\r\n', '\n').split('\n')
    out, i = [], 0
    block_start = re.compile(r'^(```|#{1,4}\s|>\s?|\s*[-*]\s+|\s*\d+[.)]\s+|(-{3,}|\*{3,})\s*$)')
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m = re.match(r'^```([\w+-]*)\s*$', line)
        if m:
            lang, buf = m.group(1), []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                buf.append(lines[i])
                i += 1
            i += 1
            cls = ' class="language-%s"' % html.escape(lang) if lang else ''
            out.append('<pre><code%s>%s</code></pre>' % (cls, html.escape('\n'.join(buf))))
            continue
        m = re.match(r'^(#{1,4})\s+(.*?)\s*#*\s*$', line)
        if m:
            level = len(m.group(1)) + 1          # page title is the h1, so "#" becomes h2
            txt = m.group(2)
            out.append('<h%d id="%s">%s</h%d>' % (level, slugify(re.sub(r'[`*_\[\]()]', '', txt)), inline(txt), level))
            i += 1
            continue
        if re.match(r'^(-{3,}|\*{3,})\s*$', line):
            out.append('<hr>')
            i += 1
            continue
        if re.match(r'^>\s?', line):
            buf = []
            while i < len(lines) and re.match(r'^>\s?', lines[i]):
                buf.append(re.sub(r'^>\s?', '', lines[i]))
                i += 1
            out.append('<blockquote>%s</blockquote>' % render('\n'.join(buf)))
            continue
        m = re.match(r'^\s*([-*]|\d+[.)])\s+(.*)$', line)
        if m:
            ordered = m.group(1)[0].isdigit()
            items = []
            pat = r'^\s*\d+[.)]\s+(.*)$' if ordered else r'^\s*[-*]\s+(.*)$'
            while i < len(lines):
                mm = re.match(pat, lines[i])
                if mm:
                    items.append(mm.group(1))
                    i += 1
                elif lines[i].startswith('  ') and lines[i].strip() and items:
                    items[-1] += ' ' + lines[i].strip()
                    i += 1
                else:
                    break
            tag = 'ol' if ordered else 'ul'
            out.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(t) for t in items), tag))
            continue
        buf = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not block_start.match(lines[i]):
            buf.append(lines[i].strip())
            i += 1
        out.append('<p>%s</p>' % inline(' '.join(buf)))
    return '\n'.join(out)


# ---------------------------------------------------------------- notes
def parse(path):
    text = path.read_text(encoding='utf-8')
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n?(.*)$', text, re.S)
    if not m:
        sys.exit('%s: the note must start with a header between --- lines (title, date, summary).' % path.name)
    meta = {}
    for ln in m.group(1).splitlines():
        if ':' in ln:
            k, v = ln.split(':', 1)
            meta[k.strip().lower()] = v.strip().strip('"\'')
    for key in ('title', 'date'):
        if not meta.get(key):
            sys.exit('%s: header is missing "%s".' % (path.name, key))
    try:
        d = datetime.date.fromisoformat(meta['date'])
    except ValueError:
        sys.exit('%s: date must look like 2026-12-09.' % path.name)
    body = m.group(2)
    plain = re.sub(r'<[^>]+>', ' ', render(body))
    return {
        'slug': slugify(path.stem),
        'title': meta['title'],
        'date': d,
        'summary': meta.get('summary', ''),
        'tags': [t.strip() for t in meta.get('tags', '').split(',') if t.strip()],
        'draft': meta.get('draft', '').lower() in ('true', 'yes', '1'),
        'html': render(body),
        'minutes': max(1, math.ceil(len(plain.split()) / 200)),
    }


def pretty(d):
    return '%s %d, %d' % (d.strftime('%b'), d.day, d.year)


# ---------------------------------------------------------------- templates
def site_bits():
    src = INDEX_HTML.read_text(encoding='utf-8')
    icon = re.search(r'<link rel="icon"[^>]*>', src)
    code = re.search(r"var GOATCOUNTER_CODE = '([^']*)';", src)
    code = code.group(1) if code and re.match(r'^[a-z0-9-]+$', code.group(1)) else ''
    return (icon.group(0) if icon else ''), code


THEME_BOOT = ("<script>try{var t=localStorage.getItem('theme');"
              "if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t);}catch(e){}</script>")

THEME_JS = ("<script>(function(){var b=document.getElementById('theme-toggle'),r=document.documentElement,"
            "mq=matchMedia('(prefers-color-scheme: dark)');function dark(){var t=r.getAttribute('data-theme');return t?t==='dark':mq.matches}"
            "function lab(){b.setAttribute('aria-label',dark()?'Switch to light theme':'Switch to dark theme')}"
            "b.addEventListener('click',function(){var n=dark()?'light':'dark';r.setAttribute('data-theme',n);"
            "try{localStorage.setItem('theme',n)}catch(e){}lab()});lab()})();</script>")

TOGGLE = ('<button class="theme-toggle" id="theme-toggle" type="button" aria-label="Switch to dark theme">'
          '<svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/>'
          '<path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
          '<svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>')


def shell(title, desc, canonical, body, og_type='website', extra_head='', ld=None):
    icon, code = site_bits()
    stats = ''
    footer_note = ''
    if code:
        stats = ("<script>(function(){var s=document.createElement('script');s.async=true;"
                 "s.src='https://gc.zgo.at/count.js';s.setAttribute('data-goatcounter','https://%s.goatcounter.com/count');"
                 "document.head.appendChild(s);})();</script>" % code)
        footer_note = ' &middot; Anonymous visit counts via <a href="https://www.goatcounter.com/" target="_blank" rel="noopener noreferrer">GoatCounter</a>. No cookies.'
    ld_tag = ''
    if ld:
        ld_tag = '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    t, d = html.escape(title), html.escape(desc)
    return '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t}</title>
  <meta name="description" content="{d}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="{author}">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{site}/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="alternate" type="application/rss+xml" title="{author}: Notes" href="/notes/feed.xml">
  {icon}
  {boot}
  <link rel="stylesheet" href="/assets/notes.css">
  {ld}
  {extra}
</head>
<body>
  <header class="site">
    <div class="wrap">
      <a class="brand" href="/">{author}</a>
      <div class="top-links">
        <a href="/">Home</a>
        <a href="/notes/">Notes</a>
        <a href="/#contact">Contact</a>
        {toggle}
      </div>
    </div>
  </header>
{body}
  <footer>
    <div class="wrap">
      <span>&copy; {year} {author} &middot; mattrenfro.com{note}</span>
      <a href="/notes/feed.xml">RSS</a>
    </div>
  </footer>
  {themejs}
  {stats}
</body>
</html>
'''.format(t=t, d=d, canonical=canonical, og_type=og_type, author=AUTHOR, site=SITE, icon=icon,
           boot=THEME_BOOT, ld=ld_tag, extra=extra_head, toggle=TOGGLE, body=body,
           year=datetime.date.today().year, note=footer_note, themejs=THEME_JS, stats=stats)


def tags_html(tags):
    return ''.join('<span class="tag">%s</span>' % html.escape(t) for t in tags)


def note_page(n):
    url = '%s/notes/%s/' % (SITE, n['slug'])
    desc = n['summary'] or ('%s, a note by %s.' % (n['title'], AUTHOR))
    meta = '<time datetime="%s">%s</time> &middot; %d min read' % (n['date'].isoformat(), pretty(n['date']), n['minutes'])
    body = '''  <main class="wrap article">
    <p class="crumb"><a href="/notes/">&larr; All notes</a></p>
    <h1>{title}</h1>
    <p class="meta">{meta}</p>
    <div class="tags">{tags}</div>
    <div class="prose">
{content}
    </div>
    <hr>
    <p class="cta">Questions, or want to work together? <a href="/#contact">Get in touch</a>.</p>
  </main>'''.format(title=html.escape(n['title']), meta=meta, tags=tags_html(n['tags']), content=n['html'])
    ld = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': n['title'], 'description': desc,
          'datePublished': n['date'].isoformat(), 'url': url, 'mainEntityOfPage': url,
          'image': SITE + '/og-image.png',
          'author': {'@type': 'Person', 'name': AUTHOR, 'url': SITE + '/'}}
    return shell('%s | %s' % (n['title'], AUTHOR), desc, url, body, og_type='article', ld=ld)


def index_page(notes):
    cards = '\n'.join('''      <article class="note-card">
        <time datetime="{iso}">{pretty}</time>
        <h2><a href="/notes/{slug}/">{title}</a></h2>
        <p>{summary}</p>
        <div class="tags">{tags}</div>
      </article>'''.format(iso=n['date'].isoformat(), pretty=pretty(n['date']), slug=n['slug'],
                           title=html.escape(n['title']), summary=html.escape(n['summary']), tags=tags_html(n['tags']))
                      for n in notes)
    body = '''  <main class="wrap article">
    <p class="crumb"><a href="/">&larr; Back to the site</a></p>
    <h1>Notes</h1>
    <p class="meta">Short write-ups on Salesforce, DevOps, web development and AI tooling.</p>
    <div class="note-list">
{cards}
    </div>
  </main>'''.format(cards=cards)
    return shell('Notes | %s' % AUTHOR, 'Short write-ups on Salesforce, DevOps, web development and AI tooling by %s.' % AUTHOR,
                 SITE + '/notes/', body)


def feed_xml(notes):
    items = ''
    for n in notes:
        dt = datetime.datetime(n['date'].year, n['date'].month, n['date'].day, 12, 0, tzinfo=datetime.timezone.utc)
        link = '%s/notes/%s/' % (SITE, n['slug'])
        items += ('    <item>\n      <title>%s</title>\n      <link>%s</link>\n      <guid>%s</guid>\n'
                  '      <pubDate>%s</pubDate>\n      <description>%s</description>\n    </item>\n'
                  % (html.escape(n['title']), link, link, email.utils.format_datetime(dt), html.escape(n['summary'])))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0">\n  <channel>\n'
            '    <title>%s: Notes</title>\n    <link>%s/notes/</link>\n'
            '    <description>Short write-ups on Salesforce, DevOps, web development and AI tooling.</description>\n'
            '    <language>en-us</language>\n%s  </channel>\n</rss>\n' % (AUTHOR, SITE, items))


def sitemap_xml(notes):
    today = datetime.date.today().isoformat()
    urls = ['  <url>\n    <loc>%s/</loc>\n    <lastmod>%s</lastmod>\n  </url>\n' % (SITE, notes[0]['date'].isoformat() if notes else today)]
    if notes:
        urls.append('  <url>\n    <loc>%s/notes/</loc>\n    <lastmod>%s</lastmod>\n  </url>\n' % (SITE, notes[0]['date'].isoformat()))
    for n in notes:
        urls.append('  <url>\n    <loc>%s/notes/%s/</loc>\n    <lastmod>%s</lastmod>\n  </url>\n' % (SITE, n['slug'], n['date'].isoformat()))
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % ''.join(urls)


# ---------------------------------------------------------------- main
def main():
    notes = []
    if SRC.is_dir():
        for p in sorted(SRC.glob('*.md')):
            if p.name.startswith('_') or p.name.lower() == 'readme.md':
                continue
            n = parse(p)
            if not n['draft']:
                notes.append(n)
    slugs = [n['slug'] for n in notes]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        sys.exit('Two notes share the file name %s.' % ', '.join(sorted(dupes)))
    notes.sort(key=lambda n: n['date'], reverse=True)

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    listing = [{'title': n['title'], 'date': n['date'].isoformat(), 'summary': n['summary'],
                'url': 'notes/%s/' % n['slug'], 'tags': n['tags']} for n in notes]
    (OUT / 'index.json').write_text(json.dumps(listing, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    if notes:
        (OUT / 'index.html').write_text(index_page(notes), encoding='utf-8')
        (OUT / 'feed.xml').write_text(feed_xml(notes), encoding='utf-8')
        for n in notes:
            d = OUT / n['slug']
            d.mkdir()
            (d / 'index.html').write_text(note_page(n), encoding='utf-8')
    (ROOT / 'sitemap.xml').write_text(sitemap_xml(notes), encoding='utf-8')
    print('Built %d note(s).' % len(notes))


if __name__ == '__main__':
    main()
