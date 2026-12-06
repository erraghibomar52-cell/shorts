#!/usr/bin/env python3
"""Cut one vertical short (1080x1920) + cover JPEG from a 16:9 episode.
usage: make_short.py SRC START END SERIES EP_NUM HOOK OUT_BASE FONT
"""
import sys, subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

src, start, end, series, ep, hook, out, font = sys.argv[1:9]
start, end = float(start), float(end)
W, H = 1080, 1920
VY = (H - 608) // 2  # video top
tmp = tempfile.mkdtemp()

def F(sz): return ImageFont.truetype(font, sz, layout_engine=ImageFont.Layout.RAQM)

def text_c(d, y, txt, sz, fill, stroke=6, sfill=(0, 0, 0)):
    f = F(sz)
    bb = d.textbbox((0, 0), txt, font=f, direction='rtl', language='ar', stroke_width=stroke)
    w = bb[2] - bb[0]
    d.text(((W - w) / 2 - bb[0], y), txt, font=f, fill=fill, direction='rtl', language='ar',
           stroke_width=stroke, stroke_fill=sfill)
    return bb[3] - bb[1]

def pill(d, y, txt, sz, bg):
    f = F(sz)
    bb = d.textbbox((0, 0), txt, font=f, direction='rtl', language='ar')
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    x0 = (W - w) / 2 - 40
    d.rounded_rectangle([x0, y, x0 + w + 80, y + h + 50], radius=30, fill=bg)
    d.text((x0 + 40 - bb[0], y + 25 - bb[1]), txt, font=f, fill='white', direction='rtl', language='ar')

def wrap(txt, sz, maxw):
    f = F(sz); words = txt.split(); lines = []; cur = ''
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f, direction='rtl', language='ar') > maxw and cur:
            lines.append(cur); cur = w_
        else: cur = t
    if cur: lines.append(cur)
    return lines

ep_label = f"الحلقة {ep}"

# overlay for the video (transparent PNG)
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
text_c(d, VY - 230, series, 96, (255, 215, 90))
pill(d, VY + 608 + 50, ep_label, 64, (200, 30, 40, 235))
text_c(d, H - 330, "تابعونا للحلقة القادمة", 52, 'white', stroke=4)
ov.save(f"{tmp}/ov.png")

# encode clip
fc = (f"[0:v]split[a][b];"
      f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.18[bg];"
      f"[b]scale={W}:-2[fg];[bg][fg]overlay=0:{VY}[v1];[v1][1:v]overlay=0:0,format=yuv420p[v]")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(start), '-to', str(end), '-i', src, '-i', f"{tmp}/ov.png",
                '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast',
                '-crf', '23', '-r', '30', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart',
                out + '.mp4'], check=True)

# cover
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(start + min(25, (end - start) / 3)), '-i', src,
                '-frames:v', '1', f"{tmp}/f.png"], check=True)
fr = Image.open(f"{tmp}/f.png").convert('RGB')
bg = fr.resize((int(fr.width * H / fr.height), H)).crop((0, 0, W, H))
s = (bg.width - W) // 2
bg = fr.resize((int(fr.width * H / fr.height), H))
bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(25))
bg = ImageEnhance.Brightness(bg).enhance(0.6)
fg = fr.resize((W, int(fr.height * W / fr.width)))
bg.paste(fg, (0, VY))
d = ImageDraw.Draw(bg)
text_c(d, 170, series, 100, (255, 215, 90))
lines = wrap(hook, 84, W - 120)[:3]
y = VY + 608 + 60
for ln in lines:
    y += text_c(d, y, ln, 84, 'white', stroke=7) + 30
pill(d, VY - 170, ep_label, 70, (200, 30, 40))
bg.save(out + '.jpg', quality=88)
print(out)
