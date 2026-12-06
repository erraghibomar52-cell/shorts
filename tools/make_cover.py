#!/usr/bin/env python3
"""ChatGPT art (no text) -> 1080x1920 JPEG cover with Arabic text.
usage: make_cover.py ART SERIES EP_NUM HOOK OUT.jpg FONT"""
import sys
from PIL import Image, ImageDraw, ImageFont
art, series, ep, hook, out, font = sys.argv[1:7]
W, H = 1080, 1920
def F(s): return ImageFont.truetype(font, s, layout_engine=ImageFont.Layout.RAQM)
im = Image.open(art).convert('RGB')
r = max(W / im.width, H / im.height)
im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
# dark gradients top and bottom for readability
g = Image.new('L', (1, H))
for y in range(H):
    a = 0
    if y < 520: a = int(170 * (1 - y / 520))
    if y > H - 760: a = int(200 * ((y - (H - 760)) / 760))
    g.putpixel((0, y), a)
im = Image.composite(Image.new('RGB', (W, H), 'black'), im, g.resize((W, H)))
d = ImageDraw.Draw(im)
def center(y, t, sz, fill, stroke=7):
    f = F(sz); bb = d.textbbox((0, 0), t, font=f, direction='rtl', language='ar', stroke_width=stroke)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), t, font=f, fill=fill, direction='rtl', language='ar', stroke_width=stroke, stroke_fill='black')
    return bb[3] - bb[1]
center(150, series, 110, (255, 215, 90))
# episode pill
lab = f"الحلقة {ep}"; f = F(72); bb = d.textbbox((0, 0), lab, font=f, direction='rtl', language='ar')
w, h = bb[2] - bb[0], bb[3] - bb[1]; x0 = (W - w) / 2 - 45; y0 = 330
d.rounded_rectangle([x0, y0, x0 + w + 90, y0 + h + 56], radius=34, fill=(200, 30, 40))
d.text((x0 + 45 - bb[0], y0 + 28 - bb[1]), lab, font=f, fill='white', direction='rtl', language='ar')
# hook (wrap)
words = hook.split(); lines = []; cur = ''
for wd in words:
    t = (cur + ' ' + wd).strip()
    if d.textlength(t, font=F(92), direction='rtl', language='ar') > W - 110 and cur: lines.append(cur); cur = wd
    else: cur = t
lines.append(cur); lines = lines[:3]
y = H - 230 - len(lines) * 125
for ln in lines: y += center(y, ln, 92, 'white', 8) + 38
im.save(out, quality=90)
print(out)
