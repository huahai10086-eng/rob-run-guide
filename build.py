#!/usr/bin/env python3
"""Static builder for Looty Bay Ledger (ROB RUN guides). Usage: python3 build.py && python3 check.py"""
import json, html, os, shutil, re
ROOT = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(ROOT, 'site.config.json')))
content = json.load(open(os.path.join(ROOT, 'content.json')))
ORIGIN, BASE, CHECKED = cfg['origin'], cfg['base'], cfg['checked']
DIST = os.path.join(ROOT, 'dist')
e = lambda s: html.escape(str(s), quote=True)
src = {s['id']: s for s in content['sources']}
guides = content['guides']
gmap = {g['slug']: g for g in guides}
pages = []  # (url, lastmod)

def url(p):
    return BASE + p.lstrip('/')

def link_text(t, self_slug=None):
    """escape, then turn 'our X guide' mentions into links (never to the page itself)"""
    out = e(t)
    pairs = [
        ('arrested-lose-money', 'arrest and money guide'),
        ('crosshair-x-overlays', 'Crosshair X and overlay guide'),
        ('free-kit-stash', 'free kit and stash guide'),
        ('veterans-server-tpm-secure-boot', 'Veterans server guide'),
        ('jail-time-calculator', 'jail time calculator'),
        ('streamer-mode', 'streamer mode guide'),
        ('offline-raids', 'offline raid guide'),
        ('patch-notes', 'latest patch notes'),
        ('settlements-clans', 'settlements guide'),
        ('new-server-timer', 'new server timer'),
        ('error-codes', 'error code guide'),
        ('anti-cheat-bans', 'anti-cheat guide'),
        ('solo-mode-cops', 'Solo mode guide'),
        ('cop-money', 'cop money guide'),
        ('beginner-guide', 'beginner guide'),
        ('jail-time', 'jail time guide'),
        ('decoders', 'decoder guide'),
        ('servers', 'servers guide'),
        ('money-bank-laundering', 'money guide'),
        ('bribes-surrender', 'bribe guide'),
        ('base-raids-decoders', 'raids guide'),
        ('cops-police', 'cops guide'),
        ('vehicles', 'cars guide'),
        ('wipe', 'wipe guide'),
    ]
    active = {label: slug for slug, label in pairs if slug != self_slug and slug in gmap}
    if not active:
        return out
    pat = re.compile('|'.join(re.escape(lbl) for lbl in sorted(active, key=len, reverse=True)))
    seen = set()
    def repl(m):
        lbl = m.group(0)
        slug = active[lbl]
        if slug in seen:
            return lbl
        seen.add(slug)
        return f'<a href="{url(slug + "/")}">{lbl}</a>'
    return pat.sub(repl, out)

CSS = open(os.path.join(ROOT, 'assets', 'site.css')).read()
TOOLS_DIR = os.path.join(ROOT, 'tools')

def tool_html(slug):
    """optional interactive widget for a guide: tools/<slug>.html, inserted after the short answer"""
    f = os.path.join(TOOLS_DIR, slug + '.html')
    return open(f).read() if os.path.exists(f) else ''

def layout(path, title, desc, body, schema=None, noindex=False):
    canonical = ORIGIN + url(path)
    meta_verify = f'<meta name="google-site-verification" content="{e(cfg["googleVerification"])}">' if cfg.get('googleVerification') else ''
    schema = schema or {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': canonical, 'description': desc}
    doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | {e(cfg["title"])}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(canonical)}">
<meta name="robots" content="{'noindex,follow' if noindex else 'index,follow'}">{meta_verify}
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canonical)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23151a17'/%3E%3Cpath d='M8 23V9h4v10h8v4z' fill='%23f2c14e'/%3E%3C/svg%3E">
<link rel="stylesheet" href="{url('assets/site.css')}">
<script type="application/ld+json">{json.dumps(schema).replace('<', chr(92) + 'u003c')}</script></head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar"><a class="brand" href="{url('')}"><span class="mark">L</span><span><b>{e(cfg["title"])}</b><small>Independent ROB RUN guides</small></span></a>
<nav><a href="{url('')}#guides">Guides</a><a href="{url('sources/')}">Sources</a><a href="{url('about/')}">About</a></nav></div></header>
{body}
<footer class="foot"><div class="wrap"><p><b>{e(cfg["title"])}</b> is an independent fan guide. Not affiliated with or endorsed by Kefir or the makers of ROB RUN. Game names belong to their owners.</p>
<p><a href="{url('about/')}">About</a> · <a href="{url('sources/')}">Sources</a> · <a href="{url('contact/')}">Contact</a> · <a href="{url('privacy/')}">Privacy</a></p></div></footer></body></html>'''
    out = os.path.join(DIST, path.strip('/'), 'index.html') if path != '404.html' else os.path.join(DIST, '404.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(doc)
    if not noindex:
        pages.append((path, schema.get('dateModified', CHECKED)))

def card(g, i):
    return f'<a class="card" href="{url(g["slug"] + "/")}"><span class="no">{i:02d}</span><span class="tag">{e(g["category"])}</span><h3>{e(g["title"])}</h3><p>{e(g["description"])}</p></a>'

def build():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, 'assets'))
    open(os.path.join(DIST, 'assets', 'site.css'), 'w').write(CSS)
    quick = ''.join(f'<li><a href="{url(g["slug"] + "/")}">{e(q)}</a></li>' for g, q in [
        (gmap['wipe'], 'When is the wipe and what do I keep?'), (gmap['servers'], 'How do I change server or join a friend?'),
        (gmap['jail-time'], 'What does jail time do now?'), (gmap['money-bank-laundering'], 'How do I open a bank account?'),
        (gmap['base-raids-decoders'], 'How do decoders and base raids work?'), (gmap['error-codes'], 'What does my error code mean?'), (gmap['cops-police'], 'How do I become a cop?'),
        (gmap['vehicles'], 'Can people steal your car — and how do you own one?'), (gmap['settlements-clans'], 'How do settlements and clans work?'), (gmap['platforms-pay-to-win'], 'Is ROB RUN on PS5 — and is it pay to win?'),
        (gmap['veterans-server-tpm-secure-boot'], 'How do I get into the Veterans server (TPM 2.0, Secure Boot)?'), (gmap['patch-notes'], 'What changed in the latest update?'),
        (gmap['streamer-mode'], 'How do I set up Streamer Mode with OBS?'), (gmap['anti-cheat-bans'], 'How do I report a cheater or appeal a ban?'),
        (gmap['jail-time-limit'], 'What is the jail time limit now?'), (gmap['secure-boot-errors'], 'How do I fix Secure Boot error E-0511 or E-0512?'), (gmap['tpm-errors'], 'How do I fix TPM error E-0522 or E-0531?')] + [(gmap[k], q) for k, q in [
        ('new-server-timer', 'When does the next fresh server open?'), ('jail-time-calculator', 'How long until I have 500 years of jail time?'),
        ('offline-raids', 'Can my base be raided while I am offline?'), ('is-rob-run-made-with-ai', 'Is ROB RUN made with AI?'),
        ('solo-mode-cops', 'How does Solo mode work and how many cops are there?'), ('decoders', 'How do decoders work and how do you get one?'),
        ('arrested-lose-money', 'Do I lose all my money when arrested?'), ('bribes-surrender', 'How do bribes and surrendering to cops work?'),
        ('free-kit-stash', 'Is there a free kit — and where do I stash loot?'), ('cop-money', 'How do cops make money in ROB RUN?'),
        ('crosshair-x-overlays', 'Can you use Crosshair X or overlays without a ban?')] if k in gmap])
    home = f'''<main id="main"><section class="hero"><div class="wrap"><p class="kicker">ROB RUN · Early Access on Steam since Nov 4, 2026</p>
<h1>ROB RUN guides that show their sources.</h1><p class="lede">Straight answers on wipes, servers, the Veterans server, jail time, money, raids, cops, cars, clans, bans and error codes — taken from Kefir's own help center and Steam announcements, with the date we checked them.</p>
<ul class="quick">{quick}</ul></div></section>
<section class="wrap section" id="guides"><h2>Guides</h2><div class="grid">{''.join(card(g, i + 1) for i, g in enumerate(guides))}</div></section>
<section class="wrap section note"><h2>How this site works</h2><p>Every guide cites official sources: the ROB RUN Help Center run by Kefir, the Steam store page and dated Steam announcements. Where we add our own suggestions, we label them. We don't publish leaks, exploits or cheats, and we haven't made up numbers the developer hasn't published.</p><p>Sources last checked {e(CHECKED)}. ROB RUN is in Early Access and changes weekly — if something here conflicts with a newer patch note, the patch note wins.</p></section></main>'''
    layout('/', 'ROB RUN Guide: Wipes, Servers, Jail Time & Error Codes', 'Source-checked ROB RUN guides: weekly wipe rules, server regions and schedule, jail time limits, bank and laundering, base raids with decoders, and every documented error code.', home,
           schema={'@context': 'https://schema.org', '@type': 'WebSite', 'name': cfg['title'], 'url': ORIGIN + url(''), 'dateModified': CHECKED})
    for g in guides:
        bib = [src[i] for i in g['sourceIds']]
        rel = [gmap[s] for s in g['related']]
        secs = ''.join(f'<section id="s{i + 1}"><h2>{e(s["heading"])}</h2>' + ''.join(f'<p>{link_text(p, g["slug"])}</p>' for p in s['paragraphs']) + (('<ul>' + ''.join(f'<li>{link_text(b, g["slug"])}</li>' for b in s['bullets']) + '</ul>') if s['bullets'] else '') + '</section>' for i, s in enumerate(g['sections']))
        toc = ''.join(f'<a href="#s{i + 1}">{e(s["heading"])}</a>' for i, s in enumerate(g['sections']))
        body = f'''<main id="main" class="wrap article"><p class="crumbs"><a href="{url('')}">Home</a> / {e(g["category"])}</p>
<header><p class="kicker">{e(g["category"])}</p><h1>{e(g["title"])}</h1><p class="lede">{e(g["description"])}</p><p class="byline">{e(cfg["title"])} editorial · Sources checked {e(g.get("modified", CHECKED))}</p></header>
<div class="cols"><article><div class="answer"><b>Short answer</b><p>{e(g["answer"])}</p></div>{tool_html(g["slug"])}{secs}
<section class="sources" id="sources"><h2>Sources</h2><ol>{''.join(f'<li><a href="{e(s["url"])}" rel="nofollow noopener">{e(s["title"])}</a></li>' for s in bib)}</ol><p class="small">Checked {e(g.get("modified", CHECKED))}. Our own suggestions are labelled as such.</p></section>
<section class="related"><h2>Keep reading</h2>{''.join(f'<a href="{url(r["slug"] + "/")}">{e(r["title"])} →</a>' for r in rel)}</section></article>
<aside><b>On this page</b>{toc}<a href="#sources">Sources</a></aside></div></main>'''
        layout('/' + g['slug'] + '/', g['seoTitle'], g['description'], body, schema={
            '@context': 'https://schema.org', '@type': 'Article', 'headline': g['title'], 'description': g['description'],
            'datePublished': g.get('published', CHECKED), 'dateModified': g.get('modified', CHECKED), 'mainEntityOfPage': ORIGIN + url(g['slug'] + '/'),
            'author': {'@type': 'Organization', 'name': cfg['title'] + ' editorial', 'url': ORIGIN + url('about/')},
            'publisher': {'@type': 'Organization', 'name': cfg['title'], 'url': ORIGIN + url('')}, 'citation': [s['url'] for s in bib]})
    def plain(path, title, desc, inner):
        layout(path, title, desc, f'<main id="main" class="wrap article narrow"><h1>{e(title)}</h1>{inner}</main>')
    plain('/about/', 'About Looty Bay Ledger', 'Who writes Looty Bay Ledger and how ROB RUN guides are researched and checked.', f'''<p class="lede">A small, independent guide site for ROB RUN players who want answers they can verify.</p>
<h2>How we work</h2><p>We start from the developer's own material: the ROB RUN Help Center operated by Kefir, the Steam store page and Kefir's Steam announcements. Each guide lists those sources and the date we checked them. We separate official facts from our own suggestions and label the suggestions.</p>
<p>AI tools help with research and drafting; every factual claim is checked against the linked source before publishing. We do not claim hands-on testing we haven't done, and we don't publish exploits, cheats or account-selling information.</p>
<h2>Not official</h2><p>This site is not affiliated with, operated or endorsed by Kefir. ROB RUN and related names are the property of their owners.</p>
<h2>Corrections</h2><p>ROB RUN is in Early Access and changes often. See the <a href="{url('contact/')}">contact page</a> for corrections.</p>''')
    plain('/sources/', 'Sources behind our ROB RUN guides', 'The official Kefir help center articles and Steam announcements used in Looty Bay Ledger guides.', '<p class="lede">Every claim on this site traces back to one of these.</p><ol class="srclist">' + ''.join(f'<li><a href="{e(s["url"])}" rel="nofollow noopener">{e(s["title"])}</a></li>' for s in content['sources']) + f'</ol><p class="small">Checked {e(CHECKED)}. When an older answer conflicts with a newer patch note, we follow the newer source.</p>')
    plain('/contact/', 'Contact and corrections', 'How to report a correction to Looty Bay Ledger.', '<p>Spotted something outdated? The fastest fix is the original source: check the latest ROB RUN patch notes on Steam. A public editorial inbox is not set up yet; until then, corrections are made when we re-check sources after each patch.</p><p>For game support (bans, purchases, lost progress) contact Kefir directly at robrun.support@kefircyprus.com — we can\'t help with accounts.</p>')
    plain('/privacy/', 'Privacy', 'Privacy information for Looty Bay Ledger.', '<p>This is a static site hosted on GitHub Pages. We do not run analytics, advertising or cookies on this site at the moment, and we don\'t collect personal data. GitHub, as the host, may process technical data such as IP addresses to deliver pages; see GitHub\'s privacy statement.</p><p>If we add analytics or advertising later, this page will be updated first and consent will be requested where required.</p>')
    layout('404.html', 'Page not found', 'This page does not exist.', f'<main id="main" class="wrap article narrow"><h1>Page not found</h1><p>Try the <a href="{url("")}">guide index</a>.</p></main>', noindex=True)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{e(ORIGIN + url(p))}</loc><lastmod>{m}</lastmod></url>' for p, m in pages) + '</urlset>\n'
    open(os.path.join(DIST, 'sitemap.xml'), 'w').write(sm)
    open(os.path.join(DIST, 'sitemap.txt'), 'w').write(''.join(ORIGIN + url(p) + '\n' for p, m in pages))
    open(os.path.join(DIST, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN + url("sitemap.xml")}\n')
    open(os.path.join(DIST, '.nojekyll'), 'w').write('')
    print(json.dumps({'pages': len(pages), 'guides': len(guides), 'origin': ORIGIN + BASE}))

build()
