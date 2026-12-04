#!/usr/bin/env python3
"""Add schema.org Article JSON-LD to guide pages (en/zh games/*/*.html). Idempotent.
Uses only facts already on the page: title, meta description, canonical URL, 'Updated YYYY-MM-DD'."""
import glob, html, json, re, subprocess, sys
MARK = 'id="rt-article-ld"'
def git_date(f):
    r = subprocess.run(['git','log','-1','--format=%cs','--',f],capture_output=True,text=True).stdout.strip()
    return r or None
n = skipped = 0
for f in sorted(glob.glob('en/games/**/*.html', recursive=True) + glob.glob('zh/games/**/*.html', recursive=True)):
    if f.endswith('/index.html'): continue
    s = open(f, encoding='utf-8', newline='').read()
    if MARK in s or '"@type": "Article"' in s or '"@type":"Article"' in s: skipped += 1; continue
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', s)
    canon = re.search(r'<link rel="canonical" href="([^"]*)"', s)
    if not (h1 and desc and canon and '</head>' in s): skipped += 1; print('SKIP', f); continue
    m = re.search(r'(?:Updated |更新)\s*(20\d\d-\d\d-\d\d)', s)
    mod = m.group(1) if m else git_date(f)
    lang = 'zh' if f.startswith('zh/') else 'en'
    data = {"@context":"https://schema.org","@type":"Article",
        "headline": html.unescape(re.sub(r'<[^>]+>','',h1.group(1))).strip()[:110],
        "description": html.unescape(desc.group(1)),
        "inLanguage": lang, "mainEntityOfPage": canon.group(1),
        "author": {"@type":"Organization","name":"RelicTrek","url":"https://relictrek.com/"},
        "publisher": {"@type":"Organization","name":"RelicTrek","url":"https://relictrek.com/"}}
    if mod: data["dateModified"] = mod
    tag = '<script type="application/ld+json" %s>%s</script>\n' % (MARK, json.dumps(data, ensure_ascii=False))
    s = s.replace('</head>', tag + '</head>', 1)
    open(f, 'w', encoding='utf-8', newline='').write(s)
    n += 1
print('added', n, 'skipped', skipped)
