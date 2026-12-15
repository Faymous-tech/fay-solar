#!/usr/bin/env python3
"""Convert the Design-canvas page (Main.dc.html) into a standalone static site.

Usage: python3 build.py <Main.dc.html> <assets_dir> <out_dir> <site_url>
"""
import re, sys, os, shutil, html as H

src, assets_dir, out, site_url = sys.argv[1:5]
s = open(src, encoding='utf-8').read()

# ---- 1. pull the parts out -------------------------------------------------
helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
tpl = re.search(r'</helmet>(.*?)</x-dc>', s, re.S).group(1).strip()
js = re.search(r'<script type="text/x-dc" data-dc-script[^>]*>(.*?)</script>', s, re.S).group(1)

# ---- 2. images: canvas blob ids -> files ------------------------------------
BLOBS = {
 '12c68e571d1de5de8204802aa188a892':'hero.jpg','2cca119e772705b9b8f4b2a687d64682':'pill.jpg',
 'bc912b9e8900d1f22d36abe7415d02dc':'founder.jpg','2b5f0944f858ef3400c53c2d7f5709bf':'founder-avatar.jpg',
 '40fd027fd7b6b0e38cee223e6ede8300':'step2.jpg','fc3650f25298d872ab46ab6ebc93c456':'step3.jpg',
 '0d0a36ac60501fa289c0617c2c5ed836':'step4.jpg','c1495dd0f9f3a5785f7c8129380b62ec':'cta.jpg',
 '13bcc0d9c6aff41250f371a34a3ae73b':'a-bulb.jpg','dce448b7bf1688cd488da04f984f19fe':'a-fan.jpg',
 '04f90e309a1a9d5fb4d0ffad84c5797d':'a-tv.jpg','d2f50a2ee5dde63c7833e5418f09e5c5':'a-fridge.jpg',
 'ba1ae0674b87e836666dda69a759200e':'a-freezer.jpg','e4484ea556e9e57711ca5dc6a9d79e5b':'a-laptop.jpg',
 'e88672842a7ba7ad03339776d10959bf':'a-ac1.jpg','c1b9461f5a6377817460d54632abb5e6':'a-ac15.jpg',
 '9e1ce2fbfd3e7ec3238c46d75eab34b4':'a-pump.jpg','3c28f3df78a73087a11b3ec3f22faadd':'a-micro.jpg',
 'f70c07eb46b6a53921023e51abb501b2':'a-iron.jpg','3fffb72d133052cc54c58288f88b9b8b':'wa-chat-bg.jpg',
 '955645e8e4404987e7118e02c2d935ce':'wa-app-icon.jpg',
}
used = set()
def blob(m):
    f = BLOBS[m.group(1)]; used.add(f); return '/assets/' + f
helmet = re.sub(r'/_blob/([a-f0-9]{32})', blob, helmet)
# self-host fonts instead of Google Fonts
helmet = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">\s*', '', helmet)
helmet = re.sub(r'<link href="https://fonts.googleapis.com/css2[^"]*" rel="stylesheet">', '<link rel="stylesheet" href="/fonts/fonts.css">', helmet)
assert 'googleapis' not in helmet
tpl = re.sub(r'/_blob/([a-f0-9]{32})', blob, tpl)
js = re.sub(r'/_blob/([a-f0-9]{32})', blob, js)
left = re.findall(r'/_blob/[a-f0-9]+', helmet + tpl + js)
assert not left, left

# ---- 3. template -> htm tagged template -------------------------------------
t = H.unescape(tpl) if '&' in tpl else tpl
t = t.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
t = re.sub(r'\s+hint-[\w-]+="[^"]*"', '', t)
t = re.sub(r'<sc-for list="\{\{\s*([\w.$]+)\s*\}\}" as="(\w+)"\s*>', r'${(\1 || []).map((\2, $index) => html`', t)
t = t.replace('</sc-for>', '`)}')
t = re.sub(r'<sc-if value="\{\{\s*([\w.$]+)\s*\}\}"\s*>', r'${(\1) ? html`', t)
t = t.replace('</sc-if>', '` : null}')
# attribute that is exactly one hole -> raw value (functions, booleans)
t = re.sub(r'([\w:-]+)="\{\{\s*([\w.$]+)\s*\}\}"', r'\1=${\2}', t)
t = re.sub(r'\{\{\s*([\w.$]+)\s*\}\}', r'${\1}', t)
assert '{{' not in t and 'sc-if' not in t and 'sc-for' not in t
# void elements must self-close for htm
t = re.sub(r'<(img|input|br|hr|meta|source)\b([^>]*?)(?<!/)>', r'<\1\2 />', t)

# ---- 4. head -----------------------------------------------------------------
title = 'Solar websites that sell for you | Fay Studios for Solar'
desc = ("Websites for Nigerian solar installers and equipment sellers that prove you're legit, "
        "give customers an instant quote, and send ready-to-buy buyers straight to your WhatsApp.")
favicon = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='16' fill='%230F3B2C'/%3E"
           "%3Ccircle cx='32' cy='32' r='11' fill='%23C5F05A'/%3E"
           "%3Cg stroke='%23C5F05A' stroke-width='4' stroke-linecap='round'%3E"
           "%3Cpath d='M32 8v6M32 50v6M8 32h6M50 32h6M15 15l4 4M45 45l4 4M15 49l4-4M45 19l4-4'/%3E%3C/g%3E%3C/svg%3E")
head = f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{H.escape(title)}</title>
<meta name="description" content="{H.escape(desc)}">
<meta name="theme-color" content="#0F3B2C">
<link rel="canonical" href="{site_url}/">
<link rel="icon" href="{favicon}">
<meta property="og:type" content="website">
<meta property="og:url" content="{site_url}/">
<meta property="og:title" content="Stop answering “how much?” all day.">
<meta property="og:description" content="{H.escape(desc)}">
<meta property="og:image" content="{site_url}/assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Stop answering “how much?” all day.">
<meta name="twitter:description" content="{H.escape(desc)}">
<meta name="twitter:image" content="{site_url}/assets/og.jpg">
<link rel="preload" as="image" href="/assets/hero.jpg">\n<link rel="preload" as="font" type="font/woff2" href="/fonts/space-grotesk-latin-400-normal.woff2" crossorigin>
{helmet.strip()}'''

page = f'''<!doctype html>
<html lang="en">
<head>
{head}
</head>
<body>
<div id="app"></div>
<noscript><p style="padding:24px;font-family:sans-serif">This page needs JavaScript. Chat with Faymous on WhatsApp: <a href="https://wa.me/2348104787081">+234 810 478 7081</a></p></noscript>
<script src="/vendor/htm-preact.umd.js"></script>
<script>
(function () {{
  var html = htmPreact.html, render = htmPreact.render, h = htmPreact.h;
  class DCLogic extends htmPreact.Component {{
    render() {{ return __tpl(this.renderVals()); }}
  }}
  function __tpl(v) {{ with (v) {{ return html`{t}`; }} }}
{js}
  render(h(Component, {{}}), document.getElementById('app'));
}})();
</script>
</body>
</html>
'''

# ---- 5. write -------------------------------------------------------------
os.makedirs(os.path.join(out, 'assets'), exist_ok=True)
os.makedirs(os.path.join(out, 'vendor'), exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
for f in sorted(used):
    shutil.copy(os.path.join(assets_dir, f), os.path.join(out, 'assets', f))
shutil.copy('node_modules/htm/preact/standalone.umd.js', os.path.join(out, 'vendor', 'htm-preact.umd.js'))
os.makedirs(os.path.join(out, 'fonts'), exist_ok=True)
css = []
for fam, pkg, weights in [('Space Grotesk', 'space-grotesk', [400, 500, 600]), ('Inter', 'inter', [400, 500, 600])]:
    for w in weights:
        fn = f'{pkg}-latin-{w}-normal.woff2'
        shutil.copy(f'node_modules/@fontsource/{pkg}/files/{fn}', os.path.join(out, 'fonts', fn))
        css.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:url(/fonts/{fn}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20A6,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}")
open(os.path.join(out, 'fonts', 'fonts.css'), 'w').write('\n'.join(css) + '\n')
print('ok: index.html', len(page)//1024, 'KB; images', len(used))
