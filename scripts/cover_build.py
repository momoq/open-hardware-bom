#!/usr/bin/env python3
"""造物工坊 IdeaForge 宣传图生成（读 cover_copy.py 配置出图）。

产物：
- cover-base.png  无字底图 1600x900：渐变底 + 右侧零件拼装面板（五零件实拍卡，
  标签条留空）。网页文字层 HTML/CSS 叠加，四语共用这一张，切语言不换图。
  零件实拍本身的丝印/包装文字除外（实拍固有）。
- cover-og-zh.png og 例外静态图（中文版，含文字）：社交抓取不执行 HTML 叠字，
  只能静态图；由同一配置生成，改文案重跑本脚本即可。
用法：python3 cover_build.py [零件图目录] [输出目录]
默认零件图 ~/workspace/open-hardware-bom/assets，输出本目录。
本文件为开源库内副本，默认读写仓库 assets/。
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cover_copy import BRAND, LINKS, COPY
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
PART_FILES = ['esp32-s3.jpg', 'oled-096.jpg', 'inmp441.jpg', 'dht22.jpg', 'speaker-3w-40mm.jpg']

SERIF_TTC = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SANS_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SANSB_TTC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
DEJAVU_SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
FACE = {'ja': 0, 'ko': 1, 'zh': 2}  # Noto CJK ttc: JP=0 KR=1 SC=2

INK = (13, 42, 46); TEAL = (14, 159, 143); TEALD = (10, 120, 108)
AMBER = (245, 166, 35); GREY = (92, 112, 114)
W, H = 1600, 900
DX, DY, DW, DH = 905, 90, 620, 685
PW, PH = 240, 138
SLOTS = [(DX + 36, DY + 92), (DX + 344, DY + 92), (DX + 36, DY + 288),
         (DX + 344, DY + 288), (DX + 190, DY + 482)]


def font(lang, sz, kind='sans'):
    if lang == 'en':
        p = {'serif': DEJAVU_SERIF_B, 'sans': DEJAVU, 'sansb': DEJAVU_B}[kind]
        return ImageFont.truetype(p, sz)
    p = {'serif': SERIF_TTC, 'sans': SANS_TTC, 'sansb': SANSB_TTC}[kind]
    return ImageFont.truetype(p, sz, index=FACE[lang])


def fit(lang, text, kind, max_w, start_sz, min_sz=12):
    sz = start_sz
    while sz > min_sz:
        f = font(lang, sz, kind)
        if f.getlength(text) <= max_w:
            return f
        sz -= 1
    return font(lang, min_sz, kind)


def thumb(name, w, h):
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)))
    x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def rr(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)


def base_canvas():
    """渐变底 + 点阵 + 右面板 + 五零件卡（无任何文字）。"""
    t = 0.65
    img = Image.new('RGB', (W, H), (243, 250, 248))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for (cx, cy, r, col, ph) in [(260, 90, 380, (14, 200, 180, 70), 0), (760, 40, 340, (120, 220, 200, 60), 2),
                                 (1450, 120, 360, (90, 180, 230, 55), 4), (1300, 860, 380, (245, 190, 90, 65), 1),
                                 (120, 820, 320, (160, 230, 205, 60), 3)]:
        dx = math.sin(t * 6.283 + ph) * 36; dy = math.cos(t * 6.283 + ph) * 22
        od.ellipse([cx - r + dx, cy - r + dy, cx + r + dx, cy + r + dy], fill=col)
    ov = ov.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([0, 0, W, 7], fill=TEAL)
    for gx in range(880, 1580, 46):
        for gy in range(60, 870, 46):
            d.ellipse([gx, gy, gx + 5, gy + 5], fill=(14, 140, 128, 110))
    # 右侧拼装框（框标题/100% 是文字层，不进底图；进度条无字保留）
    rr(d, [DX, DY, DX + DW, DY + DH], 34, fill=(255, 255, 255, 190), outline=TEAL, width=3)
    for (sx, sy) in SLOTS:
        rr(d, [sx - 6, sy - 6, sx + PW + 6, sy + PH + 44], 18, outline=(14, 159, 143, 90), width=2)
    d.line([DX + 36, DY + 78, DX + DW - 36, DY + 78], fill=(215, 232, 227), width=6)
    d.line([DX + 36, DY + 78, DX + DW - 36, DY + 78], fill=AMBER, width=6)
    # 五零件实拍卡：照片 + 空白标签条（标签文字走 HTML 层）+ 完成勾（符号非文字）
    for name, (x, y) in zip(PART_FILES, SLOTS):
        sh = Image.new('RGBA', (PW + 30, PH + 76), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        rr(sd, [15, 18, PW + 15, PH + 58], 18, fill=(20, 70, 66, 60))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        img.paste(sh, (x - 15, y - 12), sh)
        d = ImageDraw.Draw(img, 'RGBA')
        rr(d, [x, y, x + PW, y + PH + 40], 16, fill=(255, 255, 255, 255))
        img.paste(thumb(name, PW, PH), (x, y))
        d = ImageDraw.Draw(img, 'RGBA')
        rr(d, [x, y, x + PW, y + PH + 40], 16, outline=(255, 255, 255), width=3)
        d.ellipse([x + PW - 34, y + 10, x + PW - 10, y + 34], fill=TEAL)
        d.text((x + PW - 22, y + 22), '✓', font=font('en', 17), fill=(255, 255, 255), anchor='mm')
    return img


def render_og(lang='zh'):
    """og 例外：同配置生成含文字静态图（仅中文版对外）。"""
    c = COPY[lang]
    img = base_canvas()
    d = ImageDraw.Draw(img, 'RGBA')
    rr(d, [84, 72, 470, 132], 30, fill=(255, 255, 255, 225), outline=(190, 220, 213), width=2)
    d.ellipse([112, 94, 130, 112], fill=TEAL)
    d.text((146, 88), BRAND, font=font('zh', 30), fill=INK)
    for i, (line, col) in enumerate(zip(c['title'], [INK, TEALD])):
        d.text((84, 178 + i * 90), line, font=fit(lang, line, 'serif', 740, 76), fill=col)
    d.text((86, 376), c['subtitle'], font=fit(lang, c['subtitle'], 'sans', 740, 27), fill=GREY)
    for i, (big, small) in enumerate(c['badges']):
        x = 84 + i * 252
        rr(d, [x, 438, x + 232, 540], 22, fill=(255, 255, 255, 215), outline=(195, 224, 217), width=2)
        bf = fit('en', big, 'sansb', 184, 46) if big.isdigit() else fit(lang, big, 'serif', 184, 46)
        d.text((x + 24, 456), big, font=bf, fill=TEALD)
        d.text((x + 24, 510), small, font=fit(lang, small, 'sans', 184, 19, 13), fill=GREY)
    rr(d, [84, 578, 824, 678], 50, fill=(255, 255, 255, 215), outline=(195, 224, 217), width=2)
    d.line([140, 640, 768, 640], fill=TEAL, width=6)
    for i, s in enumerate(c['stages']):
        x = 140 + 628 * i / 4
        d.text((x, 600), s, font=fit(lang, s, 'sans', 140, 23), fill=INK, anchor='ma')
        d.ellipse([x - 10, 630, x + 10, 650], fill=TEAL)
    d.ellipse([768 - 17, 623, 768 + 17, 657], fill=(255, 205, 85, 150))
    d.ellipse([768 - 9, 631, 768 + 9, 649], fill=AMBER)
    d.text((86, 716), c['bottom'], font=fit(lang, c['bottom'], 'sans', 740, 25), fill=INK)
    for i, link in enumerate(LINKS):
        d.text((86, 788 + i * 36), link, font=font('en', 23), fill=GREY)
    d.text((DX + 36, DY + 30), c['frame_title'],
           font=fit(lang, c['frame_title'], 'sans', DW - 72 - 105, 30), fill=INK)
    d.text((DX + DW - 36, DY + 28), '100%', font=font('en', 34, 'sansb'), fill=TEALD, anchor='ra')
    for label, (x, y) in zip(c['parts'], SLOTS):
        d.text((x + 14, y + PH + 8), label, font=fit(lang, label, 'sans', PW - 28, 20, 13), fill=INK)
    return img


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    base = base_canvas()
    p = os.path.join(OUT, 'cover-base.png'); base.save(p)
    print(f'base: {p} {base.width}x{base.height} {os.path.getsize(p)} bytes')
    og = render_og('zh')
    p = os.path.join(OUT, 'cover.png'); og.save(p)  # og 例外静态图（中文版）
    print(f'og-zh: {p} {og.width}x{og.height} {os.path.getsize(p)} bytes')
