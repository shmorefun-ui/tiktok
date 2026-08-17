#!/usr/bin/env python3
import re

HTML = 'tiktok-shoppable-feed.html'
with open(HTML, 'r', encoding='utf-8') as f:
    html = f.read()

def b64(i):
    with open(f'ysl/b64_t{i}.txt') as fh:
        return fh.read().strip()

PNGS = ["data:image/png;base64," + b64(i) for i in range(1, 6)]

# ---------------------------------------------------------------
# 1) Replace each YSL_k JPEG constant with the transparent PNG.
#    Each line looks like: const YSL_1 = "data:image/jpeg;base64,....";
# ---------------------------------------------------------------
for k in range(5):
    pat = re.compile(r'const YSL_%d = "data:image/jpeg;base64,[^"]*";' % (k+1))
    repl = 'const YSL_%d = "%s";' % (k+1, PNGS[k])
    html, n = pat.subn(repl, html, count=1)
    assert n == 1, f"YSL_{k+1} constant not replaced (n={n})"

# ---------------------------------------------------------------
# 2) Change headline word "Sitewide" -> "Pick Lipstick For Me".
# ---------------------------------------------------------------
old_word = 'storyWord:"Sitewide",'
assert old_word in html, "storyWord anchor not found"
html = html.replace(old_word, 'storyWord:"Pick Lipstick<br>For Me",', 1)

# shrink the st-word font so the longer phrase fits nicely
old_word_css = "  .story .st-word{position:absolute;bottom:250px;left:0;right:0;z-index:4;text-align:center;font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:72px;line-height:1;color:#141018;letter-spacing:-1px;pointer-events:none;}"
assert old_word_css in html, "st-word css anchor not found"
new_word_css = "  .story .st-word{position:absolute;bottom:236px;left:0;right:0;z-index:4;text-align:center;font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:40px;line-height:1.02;color:#141018;letter-spacing:-.5px;pointer-events:none;}"
html = html.replace(old_word_css, new_word_css, 1)

# ---------------------------------------------------------------
# 3) Add a price tag inside each hero slot (cross-fades with hero).
# ---------------------------------------------------------------
old_slots = 'const slots = p.products.map((pr,i)=>`<div class="slot ${i===0?\'on\':\'\'}" id="slot-${idx}-${i}"><img src="${pr.hero}" alt="${pr.name}"></div>`).join(\'\');'
assert old_slots in html, "slots map anchor not found"
new_slots = ('const slots = p.products.map((pr,i)=>`<div class="slot ${i===0?\'on\':\'\'}" id="slot-${idx}-${i}">'
             '<img src="${pr.hero}" alt="${pr.name}">'
             '<div class="st-tag">'
             '<span class="tn">${pr.name}</span>'
             '<span class="pr">'
             '${pr.off?`<b class="off">${pr.off}</b>`:\'\'}'
             '<b class="now">${pr.price}</b>'
             '${pr.was?`<s class="was">${pr.was}</s>`:\'\'}'
             '</span>'
             '</div>'
             '</div>`).join(\'\');')
html = html.replace(old_slots, new_slots, 1)

# ---------------------------------------------------------------
# 4) CSS for the price tag. Insert after the .st-hero img rule.
# ---------------------------------------------------------------
img_css = "  .story .st-hero img{max-width:74%;max-height:100%;object-fit:contain;filter:drop-shadow(0 24px 26px rgba(70,40,50,.28));-webkit-user-drag:none;}\n"
assert img_css in html, "st-hero img css anchor not found"
tag_css = img_css + """  /* per-product price tag inside each hero slot */
  .story .st-hero .slot{flex-direction:column;}
  .story .st-tag{margin-top:14px;display:flex;flex-direction:column;align-items:center;gap:5px;pointer-events:none;}
  .story .st-tag .tn{font-size:13px;font-weight:700;letter-spacing:.2px;color:#2a2028;max-width:230px;text-align:center;line-height:1.15;}
  .story .st-tag .pr{display:flex;align-items:center;gap:8px;background:#fff;padding:6px 13px;border-radius:22px;box-shadow:0 4px 14px rgba(70,40,50,.18);}
  .story .st-tag .pr .now{font-size:18px;font-weight:800;color:#7a1230;letter-spacing:-.3px;}
  .story .st-tag .pr .was{font-size:12.5px;color:#9a9098;text-decoration:line-through;font-weight:600;}
  .story .st-tag .pr .off{font-size:10px;font-weight:800;letter-spacing:.4px;color:#fff;background:#7a1230;padding:3px 7px;border-radius:10px;}
"""
html = html.replace(img_css, tag_css, 1)

with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html)

print("OK — PNGs + price tags + headline updated. new size:", len(html))
